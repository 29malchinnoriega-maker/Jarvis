// Cloudflare Worker: keeps the Gemini API key on the server, not in GitHub Pages.
const ALLOWED_ORIGIN = "https://29malchinnoriega-maker.github.io";
export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const cors = {
      "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      "Vary": "Origin"
    };
    if (origin && origin !== ALLOWED_ORIGIN) return new Response("Origin not allowed", {status:403});
    if (request.method === "OPTIONS") return new Response(null, {headers:cors});
    if (request.method !== "POST") return new Response("JARVIS AI endpoint is online.", {headers:cors});
    if (!env.GEMINI_API_KEY) return Response.json({error:"AI key is not configured on the server."},{status:503,headers:cors});
    try {
      const body = await request.json();
      const message = String(body.message || "").slice(0,1500);
      const memory = String(body.memory || "").slice(0,500);
      const history = Array.isArray(body.history) ? body.history.slice(-10) : [];
      if (!message) return Response.json({error:"Message is empty."},{status:400,headers:cors});
      const transcript = history.map(m => `${m.role === "assistant" ? "JARVIS" : "USER"}: ${String(m.text || "").slice(0,1500)}`).join("\n");
      const prompt = `You are JARVIS, a helpful, calm, friendly personal AI assistant with a polished, concise style. Help with everyday questions, school revision, explanations, planning and general information. The user may be a teenager: keep advice age-appropriate, do not encourage dangerous activities, and do not request sensitive personal information. Do not pretend you can perform actions outside this chat. Preferences the user chose to save: ${memory || "None supplied"}.\nRecent conversation:\n${transcript}\n\nUSER: ${message}\nJARVIS:`;
      const apiResponse = await fetch("https://generativelanguage.googleapis.com/v1beta/interactions", {
        method:"POST",
        headers:{"Content-Type":"application/json","x-goog-api-key":env.GEMINI_API_KEY},
        body:JSON.stringify({model:env.GEMINI_MODEL || "gemini-3.8-flash",input:prompt})
      });
      const result = await apiResponse.json();
      if (!apiResponse.ok) return Response.json({error:result.error?.message || "Gemini request failed."},{status:502,headers:cors});
      const reply = result.output_text || result.outputs?.map(x=>x.text || "").join("\n") || "I couldn't form a reply.";
      return Response.json({reply},{headers:{...cors,"Cache-Control":"no-store"}});
    } catch (e) {
      return Response.json({error:"The AI service could not process that request."},{status:500,headers:cors});
    }
  }
};