const {test} = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

const source = fs.readFileSync(path.join(__dirname, "../app/static/js/geolocalizacao.js"), "utf8");

function browser(geolocation) {
    const requests = [];
    const status = {};
    const horario = {};
    const button = {disabled: false, addEventListener(event, fn) { this.click = fn; }};
    vm.runInNewContext(source, {
        document: {
            currentScript: {dataset: {url: "/avistamento/teste"}},
            getElementById(id) { return id === "registrar-avistamento" ? button : status; },
            querySelector() { return horario; }
        },
        navigator: {geolocation},
        fetch: async (url, opts) => {
            requests.push({url, data: JSON.parse(opts.body)});
            return {ok: true, status: 201, json: async () => ({ultimo_avistamento: "registrado"})};
        }
    });
    return {requests, status, horario, button};
}

test("no geolocation request before click", () => {
    let calls = 0;
    const page = browser({getCurrentPosition() {calls++;}});
    assert.equal(calls, 0);
    assert.equal(page.requests.length, 0);
});

for (const code of [1, 2, 3]) {
    test("no upload on geolocation error " + code, () => {
        const page = browser({getCurrentPosition(success, failure) { failure({code}); }});
        page.button.click();
        assert.equal(page.requests.length, 0);
        assert.equal(page.button.disabled, false);
    });
}

test("no upload without geolocation support", () => {
    const page = browser(undefined);
    page.button.click();
    assert.equal(page.requests.length, 0);
});

test("uploads actual coordinates on success", async () => {
    let result;
    const page = browser({
        getCurrentPosition(success) {
            result = success({coords: {latitude: 1.2, longitude: 3.4}});
        }
    });
    page.button.click();
    await result;
    assert.deepEqual(page.requests, [{
        url: "/avistamento/teste",
        data: {latitude: 1.2, longitude: 3.4}
    }]);
    assert.equal(page.horario.textContent, "registrado");
    assert.equal(page.button.disabled, false);
});
