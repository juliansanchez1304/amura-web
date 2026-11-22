// Redirige www.amurashop.es -> amurashop.es (301) conservando ruta y parámetros.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (url.hostname === "www.amurashop.es") {
    url.hostname = "amurashop.es";
    url.protocol = "https:";
    return Response.redirect(url.toString(), 301);
  }
  return context.next();
}
