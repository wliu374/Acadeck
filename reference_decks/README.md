# Reference Decks (Contrastive Taste Induction)

Place your historical `.pptx` decks into these folders to extract BOTH what you **like** and what you **dislike** in one shot:

```text
reference_decks/
├── liked/             # PPTs you are happy with (positive signals)
├── disliked/          # Optional: PPTs you dislike (e.g., bad AI drafts or cluttered decks -> hard negative signals)
├── pairs/             # Optional: same talk before -> after revision pairs (highest signal!)
│   └── talk_a/
│       ├── before.pptx   (or draft.pptx / v1.pptx)
│       └── after.pptx    (or final.pptx / v2.pptx)
└── notes.txt          # Optional: copy from notes.example.txt and list explicit likes or taboos
```

Then run from the repository root:

```bash
python runner/induct_taste.py
# Or add --with-claude --model opus for deeper qualitative synthesis
```

Outputs are saved to `taste_profiles/default/`:
- `user_taste_profile.json` — pass via `--profile` when running `runner/prepare_workspace.py`
- `TASTE_SKILL.md` — human- and agent-readable DO / DO-NOT taste skill
