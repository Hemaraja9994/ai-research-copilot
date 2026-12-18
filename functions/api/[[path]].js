// Cloudflare Pages Function: sends every /api/* request to the same code
// that the Worker version uses (src/worker.js). Static pages come from public/.
import worker from "../../src/worker.js";

export async function onRequest(context) {
  return worker.fetch(context.request, context.env);
}
