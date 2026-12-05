package com.mckevin.finops.adapter.in.web;

import com.mckevin.finops.domain.model.Allocation;
import com.mckevin.finops.domain.model.RegleMetierException;
import com.mckevin.finops.domain.model.RessourceIntrouvableException;
import com.mckevin.finops.domain.port.in.GererReferentielUseCase;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;
import java.util.List;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.BDDMockito.given;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(ReferentielController.class)
class ReferentielControllerTest {

    @Autowired
    MockMvc mvc;

    @MockBean
    GererReferentielUseCase useCase;

    @Test
    void simulationRenvoieLesAllocations() throws Exception {
        given(useCase.simulerRepartition(eq("cluster-k8s-prod"), any())).willReturn(List.of(
                new Allocation("CREDIT", new BigDecimal("70"), new BigDecimal("700.00")),
                new Allocation("MARCHES", new BigDecimal("30"), new BigDecimal("300.00"))));
        mvc.perform(post("/api/regles/cluster-k8s-prod/simulation").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"cout\":1000}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].codeCentre").value("CREDIT"))
                .andExpect(jsonPath("$[1].montant").value(300.00));
    }

    @Test
    void regleDomaineEnfreinteRenvoie422() throws Exception {
        mvc.perform(put("/api/regles").contentType(MediaType.APPLICATION_JSON).content("""
                        {"codeRessource":"licence-sast","quotesParts":[
                          {"codeCentre":"A","pourcentage":50},{"codeCentre":"B","pourcentage":40}]}"""))
                .andExpect(status().isUnprocessableEntity())
                .andExpect(jsonPath("$.detail").value(org.hamcrest.Matchers.containsString("100 %")));
    }

    @Test
    void moisInvalideRenvoie400() throws Exception {
        mvc.perform(get("/api/budgets").param("mois", "mars")).andExpect(status().isBadRequest());
    }

    @Test
    void budgetIntrouvableRenvoie404() throws Exception {
        given(useCase.evaluerBudget(any(), any(), any())).willThrow(new RessourceIntrouvableException("Budget", "X"));
        mvc.perform(get("/api/budgets/X/2027-03/etat").param("consomme", "10")).andExpect(status().isNotFound());
    }

    @Test
    void centreSurParentInconnuRenvoie422() throws Exception {
        given(useCase.enregistrerCentre(any())).willThrow(new RegleMetierException("Centre parent inconnu : Y"));
        mvc.perform(post("/api/centres").contentType(MediaType.APPLICATION_JSON).content("""
                        {"code":"X","libelle":"X","metier":"M","codeParent":"Y"}"""))
                .andExpect(status().isUnprocessableEntity());
    }
}
