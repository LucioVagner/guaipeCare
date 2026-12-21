# Protocolo de validação em aparelho

Ambiente: use um banco novo de demonstração, sem dados pessoais, e configure um servidor HTTPS de teste. Não exponha o servidor de desenvolvimento a terceiros. Registre versão do código, dispositivo, navegador e data.

| Caso | Procedimento | Critério de sucesso |
|---|---|---|
| Cadastro | Criar cuidador pelo CLI e animal pelo painel | UUID v4 e URL pública |
| NFC | Gravar a URL HTTPS em etiqueta compatível; aproximar telefone | O navegador abre o perfil correto sem app próprio |
| QR | Gerar o QR da mesma URL e ler com câmera | O perfil correto é aberto |
| Recusa | Tocar em registrar e negar localização | Perfil permanece acessível; nenhum registro novo |
| Consentimento | Autorizar localização após ação explícita | Registro no banco e horário confirmado no perfil |
| Mapa | Entrar como cuidador responsável e abrir o mapa | Histórico de coordenadas aparece apenas na área autenticada |
| Isolamento | Acessar o mapa de outro cuidador | Resposta 404 |
| Acesso anônimo | Tentar abrir painel/mapa sem sessão | Redirecionamento ao login |
| Tag inválida | Alterar aleatoriamente o identificador | Resposta 404 |
| Mobile | Abrir tela pública e painel em smartphone | Interface utilizável, sem cortes de conteúdo |

Não registre dados reais de terceiros. Use coordenadas de teste e descarte o banco após a avaliação. Documente o resultado de cada caso (aprovado/reprovado, observação e evidência sem localização de pessoas). Um teste em smartphone não equivale a avaliação de campo ou eficácia socioambiental.

## Hardware

O formato é uma etiqueta NFC passiva com registro URI/NDEF e uma coleira de segurança.
Não há bateria nem plano de dados por coleira. Os custos de hospedagem e manutenção do serviço web dependem da implantação. Qualquer estimativa de custos físicos requer cotação contemporânea, fornecedores e quantidades documentados. O QR é gerado pelo software; impressão, resistência e fixação física permanecem sob validação.
