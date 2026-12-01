"use strict";

/* ====================================================================
   PONTOS DE INTEGRAÇÃO COM O PYTHON (Flask)
   Contrato JSON de cada rota (o back precisa devolver estes campos):

   POST /api/problema    envia {tipo: "fixa"|"aleatoria", tamanho}
                         recebe {cidades: [rótulos], matriz: [[...]],
                                 vetor: [...], solucao_inicial: [...],
                                 custo_inicial}
   GET  /api/problema    devolve o problema atual (404 se ainda não existe)

   POST /api/busca-local envia {metodo, t_max, Ti, Tf, Fr}
                         recebe {linhas: [texto de cada iteração],
                                 melhor_rota, custo, tortas,
                                 comparativo: [{...}], pdf_url}

   POST /api/ag          envia {populacao, geracoes, taxa_cruzamento,
                                taxa_mutacao, intervalo}
                         recebe {linhas, melhor_rota, custo, tortas}

   POST /api/ag/analise  envia os mesmos campos do AG
                         recebe {comparativo: [{...}], pdf_url}
   ==================================================================== */
const API = {
    problema: "/api/problema",
    buscaLocal: "/api/busca-local",
    ag: "/api/ag",
    agAnalise: "/api/ag/analise",
};

let problema = null;   // problema atual (o mesmo que o back guarda em memória)

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const numero = (id) => {                       // campo vazio vira null
    const v = $(id).value.trim();
    return v === "" ? null : Number(v);
};

async function chamarApi(url, dados) {
    const opcoes = dados === undefined
        ? { method: "GET" }
        : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(dados) };
    const resp = await fetch(url, opcoes);
    if (!resp.ok) {
        const erro = await resp.json().catch(() => ({}));
        throw new Error(erro.erro || `Erro ${resp.status}`);
    }
    return resp.json();
}

/* ---------------------------- Abas ---------------------------- */
document.querySelectorAll(".aba").forEach((botao) => {
    botao.addEventListener("click", () => {
        document.querySelectorAll(".aba").forEach((b) => b.classList.toggle("ativa", b === botao));
        document.querySelectorAll(".painel").forEach((p) =>
            p.classList.toggle("ativo", p.id === "aba-" + botao.dataset.aba));
    });
});
function normalizarMetodo(valor) {
    const v = String(valor || "").trim().toLowerCase();
    if (v === "subida" || v === "subida_encosta" || v === "hill" ||
        v === "subida_tentativas" || v === "tentativas") return "subida_tentativas";
    if (v === "item" || v === "por_item" || v === "subida_por_item") return "subida_por_item";
    if (v === "tempera" || v === "têmpera" || v === "sa" ||
        v === "annealing" || v === "rpg") return "tempera";
    return v;
}
/* ------------- Campos habilitados conforme a escolha ------------- */
function atualizarCampos() {
    const tipo = document.querySelector('input[name="tipo"]:checked').value;
    $("tamanho").disabled = tipo !== "aleatoria";
    if (tipo === "fixa") $("tamanho").value = 12;

    const metodo = normalizarMetodo($("metodo").value);            // ← normaliza
    $("t_max").disabled = metodo !== "subida_tentativas";
    ["Ti", "Tf", "Fr"].forEach((id) => { $(id).disabled = metodo !== "tempera"; });
}
document.querySelectorAll('input[name="tipo"]').forEach((r) => r.addEventListener("change", atualizarCampos));
$("metodo").addEventListener("change", atualizarCampos);

/* ------------------- Exibição do problema ------------------- */
const classeRegiao = (v) => (v === 0 ? "diag" : v === 1 ? "r1" : v <= 3 ? "r2" : "r4");
function rotular(rota) {              // índices -> nomes, fechando o ciclo
    const nomes = rota.map((i) => problema.cidades[i]);
    return [...nomes, nomes[0]];
}

function mostrarProblema(p) {
    problema = p;

    $("lista-cidades").innerHTML = p.cidades.map((nome) => `<li>${esc(nome)}</li>`).join("");

    const cabecalho = p.cidades.map((nome, j) => `<th title="${esc(nome)}">${j}</th>`).join("");
    const linhas = p.matriz.map((linha, i) =>
        `<tr><th title="${esc(p.cidades[i])}">${i}</th>` +
        linha.map((v) => `<td class="${classeRegiao(v)}">${v}</td>`).join("") + "</tr>").join("");
    $("tabela-matriz").innerHTML = `<thead><tr><th></th>${cabecalho}</tr></thead><tbody>${linhas}</tbody>`;

    $("vetor").textContent = "[" + p.vetor.join(", ") + "]";
    $("solucao-inicial").textContent = "[" + p.solucao_inicial.join(", ") + "]";
    $("custo-inicial").textContent =
        `Rota inicial: ${rotular(p.solucao_inicial).join(" → ")}\nTempo total: ${p.custo_inicial} dias`;

    $("card-problema").hidden = false;
}

/* ------------------- Exibição dos resultados ------------------- */
function resumo(r) {
    const partes = [];
    if (r.melhor_rota) partes.push("Melhor rota: " + rotular(r.melhor_rota).join(" → "));
    if (r.custo !== undefined) partes.push(`Tempo total: ${r.custo} dias`);
    if (r.tortas !== undefined && r.tortas !== null)
        partes.push(`🍰 Tortas vendidas na melhor rota: ${r.tortas}`);
    return partes.join("\n");
}

function tabelaDeObjetos(lista) {
    if (!lista || lista.length === 0) return "";
    const colunas = Object.keys(lista[0]);
    const cab = colunas.map((c) => `<th>${esc(c)}</th>`).join("");
    const corpo = lista.map((l) =>
        `<tr>${colunas.map((c) => `<td>${esc(l[c])}</td>`).join("")}</tr>`).join("");
    return `<table class="tabela"><thead><tr>${cab}</tr></thead><tbody>${corpo}</tbody></table>`;
}

const linkPdf = (url) => url
    ? `<a class="botao-link" href="${esc(url)}" target="_blank" rel="noopener">Baixar relatório em PDF</a>`
    : "";

function exibirResultado(sufixo, r) {     // sufixo: "busca" ou "ag"
    $("saida-" + sufixo).textContent = (r.linhas || []).join("\n") || "Execução concluída.";

    const vendas = $("vendas-" + sufixo);
    if (vendas) vendas.textContent = (r.log_vendas || []).join("\n") || "";

    $("resumo-" + sufixo).textContent = resumo(r);
    $("comparativo-" + sufixo).innerHTML =
        tabelaDeObjetos(r.comparativo) + linkPdf(r.pdf_url);
}

async function executar(botao, sufixo, url, dados) {
    if (!problema) {
        $("saida-" + sufixo).textContent = "Gere o problema na aba Configuração antes de executar.";
        return;
    }
    botao.disabled = true;
    $("saida-" + sufixo).textContent = "Executando…";
    try {
        exibirResultado(sufixo, await chamarApi(url, dados));
    } catch (e) {
        $("saida-" + sufixo).textContent = "Erro: " + e.message;
    } finally {
        botao.disabled = false;
    }
}

/* ------------------------ Botões ------------------------ */
$("btn-gerar").addEventListener("click", async () => {
    const tipo = document.querySelector('input[name="tipo"]:checked').value;
    $("status-problema").textContent = "Gerando…";
    try {
        // PYTHON: gerar_problema(), solucao_inicial() e avalia() rodam nesta chamada
        mostrarProblema(await chamarApi(API.problema, { tipo, tamanho: numero("tamanho") }));
        $("status-problema").textContent = "Problema gerado.";
    } catch (e) {
        $("status-problema").textContent = "Erro: " + e.message;
    }
});

$("btn-busca").addEventListener("click", (ev) =>
    executar(ev.currentTarget, "busca", API.buscaLocal, {
        metodo: normalizarMetodo($("metodo").value),                 // ← normaliza
        t_max: numero("t_max"),
        Ti: numero("Ti"),
        Tf: numero("Tf"),
        Fr: numero("Fr"),
    }));
/* ------------------------ Botões do AG ------------------------ */
const btnAG        = $("btn-ag");
const btnAGAnalise = $("btn-ag-analise");

if (btnAG) {
    btnAG.addEventListener("click", (ev) =>
        executar(ev.currentTarget, "ag", API.ag, parametrosAG()));
}

if (btnAGAnalise) {
    btnAGAnalise.addEventListener("click", (ev) =>
        executar(ev.currentTarget, "ag", API.agAnalise, parametrosAG()));
}
if (r.historico && r.historico.length) {
    partes.push(`Convergência: ${r.historico[0]} → ${r.historico[r.historico.length - 1]} dias`);
}
function parametrosAG() {
    return {
        populacao: numero("populacao"),
        geracoes: numero("geracoes"),
        taxa_cruzamento: numero("taxa_cruzamento"),
        taxa_mutacao: numero("taxa_mutacao"),
        intervalo: numero("intervalo"),
        metodo: $("metodo_ag") ? $("metodo_ag").value : "roleta",   // ← novo
    };
}

/* --------------------- Relatório PDF --------------------- */
const btnPdf = $("btn-pdf");
if (btnPdf) {
    btnPdf.addEventListener("click", async () => {
        btnPdf.disabled = true;
        $("status-pdf").textContent = "Gerando PDF…";
        try {
            const r = await chamarApi("/api/relatorio", {});
            $("status-pdf").innerHTML =
                `Pronto! <a class="botao-link" href="${esc(r.pdf_url)}" ` +
                `target="_blank" rel="noopener">Abrir ${esc(r.pdf_url)}</a>`;
            window.open(r.pdf_url, "_blank");
        } catch (e) {
            $("status-pdf").textContent = "Erro: " + e.message;
        } finally {
            btnPdf.disabled = false;
        }
    });
}
/* ------------- Inicialização: carrega o problema que o back já tem ------------- */
async function iniciar() {
    atualizarCampos();
    try {
        mostrarProblema(await chamarApi(API.problema));
        $("status-problema").textContent = "Problema carregado.";
    } catch (_) {
        /* ainda não existe problema: o usuário gera na aba Configuração */
    }
}
function parametrosAG() {
    return {
        populacao: numero("populacao"),
        geracoes: numero("geracoes"),
        taxa_cruzamento: numero("taxa_cruzamento"),
        taxa_mutacao: numero("taxa_mutacao"),
        intervalo: numero("intervalo"),
        metodo: $("metodo_ag") ? $("metodo_ag").value : "roleta",   // ← novo
    };
}
iniciar();