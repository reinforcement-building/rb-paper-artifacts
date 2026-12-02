# Served name of each target model. The endpoint is $OPENAI_BASE_URL (e.g. a vLLM server).
case $1 in
  gemma-4-31b) MODEL=google/gemma-4-31B-it ;;
  gemma-4-e4b) MODEL=google/gemma-4-E4B-it ;;
  gpt-oss-120b) MODEL=openai/gpt-oss-120b ;;
  *) echo "unknown model $1 (gemma-4-31b | gemma-4-e4b | gpt-oss-120b)"; exit 1 ;;
esac
SAMPLING='{"temperature": 1.0, "top_p": 0.95, "top_k": 64}'
