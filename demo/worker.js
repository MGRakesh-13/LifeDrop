const runtimeURL = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/";
importScripts(runtimeURL+"pyodide.js");
async function boot(database) {
  const py = await loadPyodide({indexURL:runtimeURL});
  const zip = await fetch("./demo.zip");
  py.unpackArchive(await zip.arrayBuffer(), "zip");
  await py.loadPackage(["sqlite3","hashlib","ssl","jinja2","click"]);
  py.globals.set("saved",database);
  return py.runPython(`
import base64, json
from pathlib import Path
from app import create_app
db = Path("demo.sqlite")
if saved:
    db.write_bytes(base64.b64decode(saved))
client = create_app(db).test_client()
def call(path, body, csrf):
    if body:
        r = client.post(path, data=body, content_type="application/json", headers={"X-CSRF-Token":csrf})
    else:
        r = client.get(path)
    return json.dumps(dict(status=r.status_code,payload=r.get_data(as_text=True),
        database=base64.b64encode(db.read_bytes()).decode() if body and r.status_code < 300 else None))
call
`);
}
let ready;
onmessage = async ({data}) => {
  try {
    if (data.init) { ready=boot(data.database); await ready; return; }
    const call = await ready;
    const result = call(data.path,data.options.body || "",data.options.headers?.["X-CSRF-Token"] || "");
    postMessage({id:data.id,...JSON.parse(result)});
  } catch (e) { console.error(e.message);postMessage({failed:true}); }
};
