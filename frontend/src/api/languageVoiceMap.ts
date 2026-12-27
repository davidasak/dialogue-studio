// SUPPORTED_LANGUAGES codes are translation-target codes (deep-translator).
// The TTS voice catalog groups by the primary BCP-47 subtag (e.g. "zh-CN" -> "zh").
export function toVoiceLanguage(code: string): string {
  return code.split("-")[0];
}
