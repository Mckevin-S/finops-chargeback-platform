package com.mckevin.finops.adapter.out.facturation;

import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.YearMonth;

import static org.assertj.core.api.Assertions.assertThat;

class BillingIngestAdapterTest {

    private HttpServer serveur;

    private String demarrer(int statut, String corps) throws IOException {
        serveur = HttpServer.create(new InetSocketAddress("localhost", 0), 0);
        serveur.createContext("/consommations/CREDIT/2027-03", ex -> {
            byte[] b = corps.getBytes(StandardCharsets.UTF_8);
            ex.getResponseHeaders().add("Content-Type", "application/json");
            ex.sendResponseHeaders(statut, b.length);
            ex.getResponseBody().write(b);
            ex.close();
        });
        serveur.start();
        return "http://localhost:" + serveur.getAddress().getPort();
    }

    @AfterEach
    void arreter() {
        if (serveur != null) {
            serveur.stop(0);
        }
    }

    @Test
    void litLaConsommation() throws IOException {
        String url = demarrer(200, "{\"centre_cout\":\"CREDIT\",\"mois\":\"2027-03\",\"consomme_eur\":\"104.35\"}");
        assertThat(new BillingIngestAdapter(url, 2000).consommation("CREDIT", YearMonth.of(2027, 3)))
                .hasValueSatisfying(v -> assertThat(v).isEqualByComparingTo("104.35"));
    }

    @Test
    void serviceEnErreurOuAbsent() throws IOException {
        assertThat(new BillingIngestAdapter(demarrer(503, "{}"), 2000).consommation("CREDIT", YearMonth.of(2027, 3)))
                .isEmpty();
        assertThat(new BillingIngestAdapter("", 2000).consommation("CREDIT", YearMonth.of(2027, 3))).isEmpty();
    }
}
