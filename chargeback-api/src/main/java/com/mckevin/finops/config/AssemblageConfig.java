package com.mckevin.finops.config;

import com.mckevin.finops.application.ServiceReferentiel;
import com.mckevin.finops.domain.port.in.GererReferentielUseCase;
import com.mckevin.finops.domain.port.out.ReferentielRepository;
import com.mckevin.finops.domain.port.out.SourceConsommation;
import com.mckevin.finops.domain.service.MoteurRepartition;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class AssemblageConfig {

    @Bean
    MoteurRepartition moteurRepartition() {
        return new MoteurRepartition();
    }

    @Bean
    GererReferentielUseCase gererReferentielUseCase(ReferentielRepository repository, MoteurRepartition moteur,
                                                    SourceConsommation source) {
        return new ServiceReferentiel(repository, moteur, source);
    }
}
