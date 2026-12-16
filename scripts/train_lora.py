"""QLoRA fine-tune of Qwen2.5-Coder-7B-Instruct on the sqlglot training set, sized for one Kaggle T4.

    python scripts/train_lora.py TRAIN.jsonl OUT_DIR [--max-steps N]

Settings are fixed in advance and never tuned on the 28 test tasks:
rank 16, alpha 16, no dropout, all attention and MLP projections, learning rate 2e-4 (linear decay,
10 warm-up steps), effective batch 8, 1 epoch, max 8,192 tokens (longer examples are dropped and
counted), loss on the assistant reply only, seed 3407.

Writes OUT_DIR/adapter (the LoRA weights, small enough to publish), OUT_DIR/merged (fp16 weights
vLLM can serve) and OUT_DIR/train_log.json (loss curve, example counts, wall time).
"""
import argparse, json, time
from pathlib import Path

BASE = "unsloth/Qwen2.5-Coder-7B-Instruct-bnb-4bit"
MAX_LEN = 8192


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("train"); ap.add_argument("out"); ap.add_argument("--max-steps", type=int, default=-1)
    a = ap.parse_args()
    from unsloth import FastLanguageModel
    from unsloth.chat_templates import train_on_responses_only
    from datasets import Dataset
    from trl import SFTTrainer, SFTConfig

    t0 = time.time()
    model, tok = FastLanguageModel.from_pretrained(BASE, max_seq_length=MAX_LEN, load_in_4bit=True, dtype=None)
    model = FastLanguageModel.get_peft_model(
        model, r=16, lora_alpha=16, lora_dropout=0, bias="none", random_state=3407,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        use_gradient_checkpointing="unsloth")
    rows = [json.loads(l) for l in open(a.train)]
    texts = [tok.apply_chat_template(r["messages"], tokenize=False) for r in rows]
    keep = [t for t in texts if len(tok(t).input_ids) <= MAX_LEN]
    print(f"examples: {len(rows)}, kept under {MAX_LEN} tokens: {len(keep)}", flush=True)
    ds = Dataset.from_dict({"text": keep}).shuffle(seed=3407)
    trainer = SFTTrainer(
        model=model, tokenizer=tok, train_dataset=ds,
        args=SFTConfig(dataset_text_field="text", max_seq_length=MAX_LEN, packing=False,
                       per_device_train_batch_size=1, gradient_accumulation_steps=8,
                       num_train_epochs=1, max_steps=a.max_steps, learning_rate=2e-4,
                       lr_scheduler_type="linear", warmup_steps=10, optim="adamw_8bit",
                       weight_decay=0.0, fp16=True, bf16=False, logging_steps=5, seed=3407,
                       output_dir=f"{a.out}/ckpt", save_strategy="no", report_to="none"))
    trainer = train_on_responses_only(trainer, instruction_part="<|im_start|>user\n",
                                      response_part="<|im_start|>assistant\n")
    stats = trainer.train()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out / "adapter"); tok.save_pretrained(out / "adapter")
    model.save_pretrained_merged(str(out / "merged"), tok, save_method="merged_16bit")
    (out / "train_log.json").write_text(json.dumps({
        "base": BASE, "examples": len(rows), "kept": len(keep), "max_len": MAX_LEN,
        "train_loss": stats.training_loss, "steps": stats.global_step,
        "wall_seconds": round(time.time() - t0), "log": trainer.state.log_history}, indent=1))
    print("done", stats, flush=True)


if __name__ == "__main__":
    main()
