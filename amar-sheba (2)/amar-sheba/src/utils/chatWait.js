// How long a reply may take before the chat adds the "this can take up to a
// minute" line under the thinking dots. (The request itself gives up after
// ASK_TIMEOUT_MS in api/askBackend.js, then the local engine answers.)
export const SLOW_NOTE_MS = 8000;
