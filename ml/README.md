# Mood classifier

`train.py` downloads nothing by itself: fetch the GoEmotions splits first, then train.

```bash
mkdir -p data && cd data
B=https://raw.githubusercontent.com/google-research/google-research/master/goemotions/data
for f in train.tsv dev.tsv test.tsv emotions.txt; do curl -sSLO $B/$f; done
cd .. && python train.py        # writes ../backend/app/model/mood_classifier.joblib + metrics.json
```

`mood_classifier.ipynb` walks through the same steps with outputs. GoEmotions © Google, CC BY 4.0 (Demszky et al., 2020).
