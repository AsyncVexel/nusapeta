"""Rekomendasi berbasis konten: TF-IDF + cosine similarity + kedekatan.

Model ini tidak memakai LLM/API, tidak memprediksi kualitas usaha, dan bukan
pencarian semantik mendalam. Vocabulary/IDF dipelajari dari dataset aktif.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from core.geo import with_distances

TEXT_COLUMNS = ["nama", "jenis", "kategori", "kota", "provinsi", "deskripsi", "kata_kunci"]
STOP_WORDS_ID = [
    "ada", "adalah", "agar", "atau", "bagi", "bisa", "buat", "cari", "carikan",
    "dan", "dari", "dekat", "dengan", "di", "ini", "ingin", "itu", "ke",
    "lokasi", "mau", "menjadi", "oleh", "pada", "saya", "sebuah", "tempat",
    "tersebut", "untuk", "yang",
]
SCORE_COLUMNS = ["jarak_km", "skor_teks", "skor_jarak", "skor_total", "kata_cocok"]


@dataclass
class ContentRecommender:
    data: pd.DataFrame
    vectorizer: TfidfVectorizer
    matrix: csr_matrix

    @classmethod
    def fit(cls, data: pd.DataFrame) -> "ContentRecommender":
        if data.empty:
            raise ValueError("Tidak dapat melatih indeks dari dataset kosong.")
        df = data.copy().reset_index(drop=True)
        corpus = df[TEXT_COLUMNS].fillna("").astype(str).agg(" ".join, axis=1)
        vectorizer = TfidfVectorizer(
            lowercase=True, strip_accents="unicode", ngram_range=(1, 2),
            sublinear_tf=True, stop_words=STOP_WORDS_ID, max_features=12000,
        )
        try:
            matrix = vectorizer.fit_transform(corpus).tocsr()
        except ValueError as exc:
            raise ValueError("Tidak ada kosakata yang dapat dipelajari dari data.") from exc
        return cls(df, vectorizer, matrix)

    def recommend(
        self,
        query: str,
        origin: tuple[float, float],
        candidate_ids: Sequence[str] | None = None,
        text_weight: float = 0.75,
        top_k: int = 3,
        distance_scale_km: float = 5.0,
    ) -> pd.DataFrame:
        if not np.isfinite(text_weight) or not 0 <= text_weight <= 1:
            raise ValueError("Bobot teks harus berada di antara 0 dan 1.")
        if not np.isfinite(distance_scale_km) or distance_scale_km <= 0:
            raise ValueError("Skala jarak harus positif dan hingga.")
        if not isinstance(top_k, (int, np.integer)) or isinstance(top_k, bool) or top_k < 1:
            raise ValueError("top_k harus bilangan bulat positif.")
        query = str(query).strip()
        if len(query) > 240:
            raise ValueError("Kueri maksimum 240 karakter.")
        data = with_distances(self.data, origin)
        for col in SCORE_COLUMNS[1:-1]:
            data[col] = 0.0
        data["kata_cocok"] = ""
        if not query:
            return data.iloc[0:0].copy()
        q = self.vectorizer.transform([query])
        if q.nnz == 0:  # Abstain, tidak membuat rekomendasi acak.
            return data.iloc[0:0].copy()
        text_scores = cosine_similarity(q, self.matrix).ravel()
        data["skor_teks"] = np.clip(text_scores, 0, 1)
        data["skor_jarak"] = 1 / (1 + data["jarak_km"] / distance_scale_km)
        data["skor_total"] = text_weight * data["skor_teks"] + (1 - text_weight) * data["skor_jarak"]
        eligible = data["skor_teks"].gt(1e-12)
        if candidate_ids is not None:
            eligible &= data["id"].isin(candidate_ids)
        ranked = data.loc[eligible].sort_values(
            ["skor_total", "jarak_km", "id"], ascending=[False, True, True], kind="stable"
        ).head(top_k).copy()
        vocabulary = self.vectorizer.get_feature_names_out()
        for idx in ranked.index:
            contributions = self.matrix[idx].multiply(q).tocsr()
            order = np.argsort(-contributions.data, kind="stable")[:3]
            ranked.at[idx, "kata_cocok"] = ", ".join(vocabulary[contributions.indices[order]])
        return ranked.reset_index(drop=True)
