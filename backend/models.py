from llama_cpp import Llama
import multiprocessing

def load_models():
    total_cores = multiprocessing.cpu_count()
    threads = max(1, total_cores - 2)
    chat_model = Llama(
        model_path="D:/vasuki/models/qwen2.5-3b-instruct-q4_k_m.gguf",
        n_ctx=2048,
        n_threads = threads,
        n_batch = 256,
        verbose = True
    )
    embed_model = Llama(
        model_path="D:/vasuki/models/nomic-embed-text-v1.5.Q4_K_M.gguf",
        embedding=True,
        n_threads = threads,
        verbose= True
    )
    return chat_model, embed_model