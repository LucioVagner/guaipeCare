const script = document.currentScript;
const botao = document.getElementById("registrar-avistamento");
const statusLocalizacao = document.getElementById("status-localizacao");
const horario = document.querySelector(".horario-avistamento");

async function enviarAvistamento(posicao) {
    try {
        const resposta = await fetch(script.dataset.url, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                latitude: posicao.coords.latitude,
                longitude: posicao.coords.longitude
            })
        });
        if (resposta.status === 429) {
            statusLocalizacao.textContent = "Aguarde um instante antes de tentar novamente.";
            return;
        }
        if (!resposta.ok) throw new Error("Falha no registro");
        const dados = await resposta.json();
        horario.textContent = dados.ultimo_avistamento;
        statusLocalizacao.textContent = "Avistamento registrado.";
    } catch {
        statusLocalizacao.textContent = "Não foi possível registrar o avistamento. Tente novamente.";
    } finally {
        botao.disabled = false;
    }
}

botao.addEventListener("click", () => {
    if (!navigator.geolocation) {
        statusLocalizacao.textContent = "Geolocalização indisponível neste navegador.";
        return;
    }
    botao.disabled = true;
    statusLocalizacao.textContent = "Aguardando sua localização...";
    navigator.geolocation.getCurrentPosition(
        enviarAvistamento,
        (erro) => {
            const mensagens = {
                1: "Permissão de localização negada. Nenhum avistamento registrado.",
                2: "Localização indisponível. Nenhum avistamento registrado.",
                3: "Tempo de espera esgotado. Nenhum avistamento registrado."
            };
            statusLocalizacao.textContent = mensagens[erro.code] || "Não foi possível obter a localização.";
            botao.disabled = false;
        },
        {enableHighAccuracy: true, timeout: 12000, maximumAge: 0}
    );
});
