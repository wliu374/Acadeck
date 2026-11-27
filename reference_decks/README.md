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
└── notes.txt          # Optional: 1-2 lines of explicit likes or taboos
```

Then run:

```powershell
python memslides_upgrade/runner/induct_taste.py
# Or add --with-claude --model opus for deeper qualitative synthesis
```

Outputs are saved to `memslides_upgrade/taste_profiles/default/`:
- `user_taste_profile.json` — pass via `--profile` when generating a new deck
- `TASTE_SKILL.md` — readable DO / DO-NOT taste skill
