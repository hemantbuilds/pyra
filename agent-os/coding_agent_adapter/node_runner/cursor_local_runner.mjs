#!/usr/bin/env node
/**
 * Isolated Cursor Local SDK runner.
 * Python must not import @cursor/sdk. This process is the integration boundary.
 * If the SDK is absent, exit non-zero without contacting Cursor.
 */
import { stdin } from "node:process";

async function readStdin() {
  const chunks = [];
  for await (const chunk of stdin) chunks.push(chunk);
  return Buffer.concat(chunks).toString("utf8");
}

async function main() {
  const raw = await readStdin();
  const req = JSON.parse(raw || "{}");
  let Agent;
  try {
    ({ Agent } = await import("@cursor/sdk"));
  } catch (err) {
    console.error("cursor_sdk_absent");
    process.exit(2);
  }
  if (!process.env.CURSOR_API_KEY) {
    console.log(JSON.stringify({ status: "failed", errors: ["authentication_failed"] }));
    process.exit(1);
  }
  const agent = await Agent.create({
    apiKey: process.env.CURSOR_API_KEY,
    model: { id: "composer-2.5" },
    local: { cwd: req.cwd },
  });
  const run = await agent.send(req.prompt || "");
  const result = await run.wait();
  const status = result?.status === "finished" ? "completed" : result?.status || "failed";
  console.log(
    JSON.stringify({
      status,
      summary: typeof result?.result === "string" ? result.result.slice(0, 2000) : "",
      proposed_changes: [],
      errors: result?.error ? [String(result.error.message || result.error)] : [],
    }),
  );
}

main().catch((err) => {
  console.error(String(err && err.message ? err.message : err));
  process.exit(1);
});
