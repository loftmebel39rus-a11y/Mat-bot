import hashlib
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class MatureConfig:
    max_len: int = 480
    default_style: str = "cinematic boudoir, film noir, 85mm lens, rim light, teal and orange"

class MaturePromptCompiler:
    __slots__ = ("_config",)
    
    def __init__(self, config: MatureConfig = MatureConfig()):
        self._config = config

    def compile_erotic_visual(self, subject: str, mood: str = "sensual") -> str:
        moods = {
            "sensual": "томный взгляд из-под ресниц, прикушенная губа, разметавшиеся волосы",
            "mystery": "глубокие тени, силуэт, загадочная улыбка, полумрак",
            "passion": "изогнутая спина, капельки пота на коже, контровой свет, драматизм",
            "dominant": "строгий взгляд, кожа и латекс, холодный свет, власть"
        }
        textures = [
            "полупрозрачный шелк", "черное кружево", "мокрый атлас", 
            "позолоченная сетка", "бархат на обнаженных плечах"
        ]
        subject_hash = int(hashlib.md5(subject.encode('utf-8')).hexdigest(), 16)
        selected_texture = textures[subject_hash % len(textures)]
        
        prompt = (
            f"{self._config.default_style}, крупный план, {subject}. "
            f"Текстуры: {selected_texture}. "
            f"Настроение: {moods.get(mood, moods['sensual'])}. "
            f"Максимальная детализация кожи, влажный блеск, объемный свет. "
            f"Кадр из арт-хаусного фильма."
        )
        if len(prompt) > self._config.max_len:
            prompt = prompt[:self._config.max_len - 3].rstrip() + "..."
        return prompt

    def compile_erotic_text(self, topic: str, vak: str = "kinesthetic") -> str:
        hooks = {
            "kinesthetic": "Почувствуйте, как шелк скользит по коже...",
            "visual": "Представьте этот взгляд, от которого перехватывает дыхание...",
            "audio": "Услышьте этот шепот в полной тишине..."
        }
        return (
            f"{hooks.get(vak, hooks['kinesthetic'])} {topic}. "
            "Это не то, что вы видите. Это то, что вы чувствуете, когда закрываете глаза. "
            "И самое опасное — вы уже хотите увидеть продолжение."
        )