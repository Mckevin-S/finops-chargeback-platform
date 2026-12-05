package com.mckevin.finops.adapter.out.facturation;

import com.mckevin.finops.domain.port.out.SourceConsommation;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.util.Optional;

/** Lit la consommation dans billing-ingest ; sans réponse, l'état du budget est calculé sur 0 et signalé dans les logs. */
@Component
class BillingIngestAdapter implements SourceConsommation {

    private static final Logger LOG = LoggerFactory.getLogger(BillingIngestAdapter.class);

    record Consommation(String centre_cout, String mois, BigDecimal consomme_eur) { }

    private final RestClient client;
    private final boolean actif;

    BillingIngestAdapter(@Value("${app.billing.url:}") String url, @Value("${app.billing.delai-ms:2000}") int delaiMs) {
        this.actif = url != null && !url.isBlank();
        SimpleClientHttpRequestFactory f = new SimpleClientHttpRequestFactory();
        f.setConnectTimeout(delaiMs);
        f.setReadTimeout(delaiMs);
        this.client = RestClient.builder().baseUrl(actif ? url : "http://localhost").requestFactory(f).build();
    }

    @Override
    public Optional<BigDecimal> consommation(String codeCentre, YearMonth mois) {
        if (!actif) {
            return Optional.empty();
        }
        try {
            Consommation c = client.get().uri("/consommations/{centre}/{mois}", codeCentre, mois.toString())
                    .retrieve().body(Consommation.class);
            return Optional.ofNullable(c).map(Consommation::consomme_eur);
        } catch (RestClientException e) {
            LOG.warn("billing-ingest indisponible pour {} {} : {}", codeCentre, mois, e.getMessage());
            return Optional.empty();
        }
    }
}
