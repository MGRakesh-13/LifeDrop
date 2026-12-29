// Run the existing Flask routes in a worker. No form data goes to the host.
const demoWorker = new Worker("./worker.js");
const demoPending = new Map();
let demoId = 0;
let demoError;
function failDemo() {
  demoError = new Error("Could not start the demo. Please reload the page.");
  for (const pending of demoPending.values()) pending.reject(demoError);
  demoPending.clear();
}
demoWorker.onerror = failDemo;
demoWorker.onmessage = ({data}) => {
  if (data.failed) return failDemo();
  const entry = demoPending.get(data.id);
  demoPending.delete(data.id);
  if (data.database) {
    try { sessionStorage.setItem("lifedrop-demo-v1",data.database); } catch {}
  }
  entry.resolve(new Response(data.payload,{status:data.status}));
};
demoWorker.postMessage({init:true,database:sessionStorage.getItem("lifedrop-demo-v1")});
function demoRequest(path, options) {
  if (demoError) return Promise.reject(demoError);
  return new Promise((resolve, reject) => {
    const id = ++demoId;
    demoPending.set(id,{resolve,reject});
    demoWorker.postMessage({id,path,options});
  });
}
