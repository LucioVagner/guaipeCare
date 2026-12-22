# GuaipeCare

Coleira inteligente comunitária com NFC e aplicação web para consultar informações de saúde de cães e gatos e registrar avistamentos voluntários. A tag armazena apenas uma URL: não depende de GPS ativo ou bateria na coleira.

Projeto desenvolvido na disciplina de **Metodologia Científica para Computação**, Universidade Federal de Pelotas (UFPel).

**English:** A Flask/SQLite prototype for NFC-based community animal care. It provides public animal profiles, protected caregiver dashboards, vaccination records and optional browser-based sighting submissions, without continuous GPS tracking.

## Funcionamento

1. A pessoa lê a tag NFC (ou acessa a URL do animal) e abre o perfil no navegador.
2. O perfil apresenta as informações cadastradas, galeria e horário do último avistamento.
3. Ao tocar em **Registrar avistamento**, o navegador solicita permissão para obter a localização.
4. Somente quando a localização é obtida e a API confirma o registro, o horário é atualizado.

```text
Tag NFC → GET /a/<tag> → perfil do animal
                           ↓ registro voluntário
                 Geolocation API + fetch
                           ↓
                 POST /avistamento/<tag>
                           ↓
                    Flask → SQLite
```

Esse fluxo registra a posição do dispositivo que encontrou o animal, não a posição contínua do animal.

## Galeria do protótipo

![Fluxo conceitual: cadastro do animal, gravação da URL na tag NFC, leitura pelo celular e avistamento opcional](docs/images/fluxo-nfc.jpg)

*Visão geral do projeto: cadastro, identificação por NFC, consulta ao perfil e registro voluntário de avistamentos.*

<table>
  <thead>
    <tr>
      <th>Tela de animais cadastrados</th>
      <th>Perfil público — Almofadinhas</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center"><img src="docs/images/animais-cadastrados.jpg" alt="Tela inicial de demonstração com os perfis Almofadinhas e Caramelo" width="420"></td>
      <td align="center"><img src="docs/images/perfil-almofadinhas.jpg" alt="Ficha pública da Almofadinhas com foto, identificação e descrição" width="275"></td>
    </tr>
  </tbody>
</table>

Figuras do próprio trabalho acadêmico, referentes à versão do protótipo documentada no artigo. Os identificadores e detalhes da interface podem diferir da implementação atual.

## Demonstração local

Testado com Python 3.12 e Flask 3.1.

```bash
git clone https://github.com/LucioVagner/guaipeCare.git
cd guaipeCare
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

Abra [http://localhost:5000](http://localhost:5000). Com um banco novo, o modo de demonstração cadastra dois perfis ilustrativos, sem localizações ou registros de vacinação inventados.

| Animal | Perfil |
|---|---|
| Almofadinhas | [localhost:5000/a/almofadinhas](http://localhost:5000/a/almofadinhas) |
| Caramelo | [localhost:5000/a/QI3u1Kd84hk](http://localhost:5000/a/QI3u1Kd84hk) |

`python seed.py` adiciona os perfis ausentes sem sobrescrever os registros existentes. Um banco criado em versões anteriores poderá conter dados antigos de demonstração: use outro arquivo SQLite para testar esta versão sem alterar seu banco anterior.

```bash
GUIAPECARE_DATABASE_URL=sqlite:///demo-nova.db python run.py
```

### Área de cuidadores

Crie um cuidador pelo terminal (a senha é solicitada sem exibição):

```bash
flask --app run criar-cuidador --usuario cuidador
```

Entre em [http://localhost:5000/admin/login](http://localhost:5000/admin/login) com suas credenciais. No painel, cadastre animais, edite o perfil e registre/edite vacinas. Cada novo animal recebe um UUID v4. É possível gerar um QR Code e copiar a URL pública para gravação em uma tag NFC. Após um avistamento, o cuidador responsável pode consultar o histórico e abrir o mapa Leaflet/OpenStreetMap.

Para vincular um perfil antigo de demonstração à conta criada:

```bash
flask --app run atribuir-animal almofadinhas cuidador
```

O comando só atribui animais que ainda não possuem cuidador. Faça backup do arquivo SQLite antes de atualizar: ao iniciar, a aplicação cria novas tabelas e adiciona as colunas ausentes de forma incremental. As tags e registros anteriores são mantidos.

### Usar com uma tag NFC

Grave um registro URI/NDEF na tag, contendo a URL HTTPS do perfil, por exemplo `https://seu-dominio/a/almofadinhas`. O celular precisa oferecer suporte à leitura dessa tag. O navegador exige um contexto seguro (HTTPS ou localhost) para geolocalização.

## API

| Método e rota | Função |
|---|---|
| `GET /` | Menu dos animais no modo demo |
| `GET /a/<tag>` | Perfil público |
| `POST /avistamento/<tag>` | Registrar coordenadas |
| `GET /tecnologias` | Material de apresentação do projeto |
| `GET/POST /admin/login` | Autenticação do cuidador |
| `GET /admin/` | Painel dos animais vinculados |
| `GET/POST /admin/animais/novo` | Cadastro |
| `GET/POST /admin/animais/<tag>/editar` | Edição de perfil |
| `POST /admin/animais/<tag>/vacinas` | Cadastro ou edição de vacina |
| `GET /admin/animais/<tag>/mapa` | Histórico protegido |
| `GET /admin/animais/<tag>/qr` | QR Code para a URL pública |
| `POST /admin/logout` | Encerrar sessão |

O endpoint aceita JSON com números dentro dos limites de latitude e longitude. Retorna 201 em caso de sucesso, 400 para dados inválidos, 404 para tags inexistentes, 413 para requisições grandes e 429 para registros repetidos no intervalo configurado.

Exemplo **somente para teste com banco de demonstração**, usando coordenadas fictícias:

```bash
curl -X POST http://localhost:5000/avistamento/almofadinhas \
  -H 'Content-Type: application/json' \
  -d '{"latitude": 0, "longitude": 0}'
```

Para consultar registros localmente, use `python ver_avistamentos.py`. O comando imprime coordenadas; restrinja o acesso ao terminal e banco.

## Privacidade e segurança

- A geolocalização é solicitada apenas após ação explícita. Permissão negada, falhas ou timeout não geram nenhum registro.
- Os perfis públicos exibem o horário, não as coordenadas.
- A aplicação armazena coordenadas, horário e ID do animal, sem exigir cadastro do visitante. Logs do servidor de hospedagem podem conter informações de acesso.
- Há validação de coordenadas, limite de corpo da requisição e intervalo de 60 segundos entre registros de uma mesma tag. O intervalo é uma proteção simples, não uma garantia contra abuso simultâneo ou falsificação de GPS.
- Novos perfis usam UUID v4 aleatório. As tags legadas continuam válidas para não inutilizar as coleiras já gravadas.
- A senha do cuidador é armazenada como hash; formulários administrativos usam proteção CSRF e as rotas exigem uma sessão autenticada. Cada cuidador acessa apenas seus animais. Não há cadastro público de cuidadores.
- O mapa requer autorização e não é enviado nas páginas públicas. Ao solicitar a visualização cartográfica, o navegador usa o Leaflet e tiles do OpenStreetMap, cujo provedor pode receber o IP e a região visualizada. A tabela de registros pode ser consultada sem carregar tiles.
- O horário do avistamento é registrado pelo servidor. Coordenadas declaradas pelo navegador não demonstram, por si sós, a presença física do animal.

O modo de demonstração é o padrão para uso local. Fora da demo, defina `GUIAPECARE_DEMO=0`, forneça uma `SECRET_KEY` própria e configure o banco via `GUIAPECARE_DATABASE_URL`. A listagem de animais fica desativada e não há seed automático.

Não exponha o servidor de desenvolvimento do Flask à internet. Para uma implantação real, use um servidor de produção, HTTPS, `GUIAPECARE_HTTPS=1`, chave secreta persistente e uma política de retenção de dados. A versão ainda requer auditoria de segurança, limitação de tentativas de login e registros abusivos, além de revisão de consentimento e privacidade. Não use dados reais de pessoas ou animais sem autorização. Confira a URL gerada antes de gravar uma tag ou imprimir o QR Code.

## Testes

```bash
python -m unittest discover -s tests -v
node --test tests/geolocalizacao.test.js
```

Os testes Python cobrem perfis públicos, coordenadas inválidas, consentimento no fluxo, autenticação, isolamento entre cuidadores, CSRF, cadastro/edição, vacinas e autorização do mapa/QR. Os testes JavaScript simulam o navegador e verificam que não há envio sem ação ou autorização. Não são testes físicos de NFC ou de GPS, nem auditoria de segurança.

Consulte [o protocolo de validação manual](docs/validacao.md) para os testes de ponta a ponta restantes.

## Estrutura

```text
app/
  models.py                  Animal, Avistamento, Cuidador e Vacina
  routes_public.py           Páginas e endpoint de avistamento
  routes_admin.py            Autenticação, cadastro, mapa e QR
  templates/                 Perfis, menu demo, apresentação
  static/                    CSS, JavaScript e mídia
tests/                       Testes de backend e geolocalização
config.py                    Configuração local e de demonstração
run.py                       Ponto de entrada
seed.py                      Perfis de teste
ver_avistamentos.py           Consulta local do histórico
docs/                        Material acadêmico
```

[Business Model Canvas](docs/canvas_guaipecare.pdf)

## Escopo

O protótipo contempla perfis, galeria, registro voluntário, persistência SQLite, painel autenticado, cadastro e edição por cuidador, histórico de vacinas, mapa protegido e geração de QR Code. A nova revisão foi testada em software; ainda é necessário validar o fluxo completo em um aparelho NFC real por HTTPS, inclusive o carregamento do mapa e a leitura do QR impresso.

Implantação piloto, avaliação da resistência física da coleira, alertas automatizados, registro estruturado de múltiplas alimentações e avaliação formal de usabilidade são trabalhos futuros.

## Equipe

- Lucas Dias
- Lúcio Vagner
- Luísa Böhm

**Professoras:** Ana Marilza Pernas e Tatiana Aires.

Universidade Federal de Pelotas — UFPel
