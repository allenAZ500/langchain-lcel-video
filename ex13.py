import subprocess
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pydub")
from manim import *


def audio_len(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        text=True,
    )
    return float(out.strip())


class LangChainPipeScene(Scene):
    def wait_for(self, audio_path: str, used: float = 0.0) -> None:
        """Hold the frame for whatever time remains in the audio clip."""
        remaining = audio_len(audio_path) - used
        if remaining > 0:
            self.wait(remaining)

    def construct(self):
        beats = Path("audio_beats")

        def make_node(label_text, sub_text, color):
            box = RoundedRectangle(
                corner_radius=0.15, width=2.5, height=1.3, color=color, fill_opacity=0.15
            )
            label = Text(label_text, font_size=21, weight=BOLD).move_to(
                box.get_center() + UP * 0.2
            )
            sub = Text(sub_text, font_size=13, color=GRAY_B).move_to(
                box.get_center() + DOWN * 0.25
            )
            return VGroup(box, label, sub)

        # --- Beat 0: Brief Origin & AI Context ---
        b0 = str(beats / "00_origin.mp3")
        self.add_sound(b0)

        origin_title = Text(
            "How LangChain Started", font_size=34, weight=BOLD, color=YELLOW_B
        ).to_edge(UP, buff=1.1)
        m1 = Text(
            "Oct 2022   ·  Harrison Chase launches open-source package",
            font="Monospace",
            font_size=19,
            color=BLUE_B,
        )
        m2 = Text(
            "Nov 2022   ·  ChatGPT sparks the generative AI boom",
            font="Monospace",
            font_size=19,
            color=GREEN_B,
        )
        m3 = Text(
            "Today      ·  Standard glue for connecting AI to Python apps",
            font="Monospace",
            font_size=19,
            color=ORANGE,
        )
        timeline = VGroup(m1, m2, m3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.45
        ).move_to(DOWN * 0.2)

        self.play(Write(origin_title), run_time=0.8)
        self.play(FadeIn(m1, shift=RIGHT * 0.2), run_time=0.7)
        self.play(FadeIn(m2, shift=RIGHT * 0.2), run_time=0.7)
        self.play(FadeIn(m3, shift=RIGHT * 0.2), run_time=0.7)
        self.wait_for(b0, used=2.9)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)

        # --- Beat 1: Intro & Pipeline Construction ---
        b1 = str(beats / "01_intro.mp3")
        self.add_sound(b1)

        title = Text("LangChain LCEL: Linear Data Pipeline", font_size=34).to_edge(UP)
        prompt_node = make_node("ChatPrompt", "Template + Vars", BLUE)
        llm_node = make_node("ChatModel", "GPT · Claude · Ollama", GREEN)
        parser_node = make_node("OutputParser", "Pydantic / str", ORANGE)
        pipe1 = Text("|", font_size=40, color=YELLOW)
        pipe2 = Text("|", font_size=40, color=YELLOW)
        pipeline = VGroup(prompt_node, pipe1, llm_node, pipe2, parser_node).arrange(
            RIGHT, buff=0.25
        ).move_to(UP * 0.45)

        extra_note = Text(
            "(simplified — chains can include extra steps like retrievers or formatters)",
            font_size=14,
            color=GRAY_C,
        ).next_to(pipeline, DOWN, buff=0.35)

        self.play(Write(title), run_time=1.0)
        self.play(FadeIn(prompt_node, shift=RIGHT * 0.3), run_time=0.8)
        self.play(Write(pipe1), FadeIn(llm_node, shift=RIGHT * 0.3), run_time=0.8)
        self.play(Write(pipe2), FadeIn(parser_node, shift=RIGHT * 0.3), run_time=0.8)
        self.play(FadeIn(extra_note), run_time=0.6)
        self.wait_for(b1, used=4.0)

        # --- Beat 2: Pipe Code + Universal Analogy ---
        b2 = str(beats / "02_pipe_code.mp3")
        self.add_sound(b2)
        pipe_analogy = Text(
            "output  -->  next step's input",
            font="Monospace",
            font_size=18,
            color=GRAY_C,
        ).next_to(pipeline, DOWN, buff=0.65)
        code = Text(
            "chain = prompt | llm | parser",
            font="Monospace",
            font_size=24,
            color=YELLOW_B,
        ).next_to(pipe_analogy, DOWN, buff=0.25)

        self.play(FadeOut(extra_note), FadeIn(pipe_analogy, shift=UP * 0.15), run_time=0.8)
        self.play(Write(code), run_time=1.2)
        self.wait_for(b2, used=2.0)

        # --- Beat 3: Payload Packet ---
        b3 = str(beats / "03_packet.mp3")
        self.add_sound(b3)
        packet = Dot(radius=0.14, color=WHITE).next_to(prompt_node, LEFT, buff=0.95)
        packet_label = Text(
            '{"topic":\n "pipes"}',
            font="Monospace",
            font_size=14,
            line_spacing=0.9,
        ).next_to(packet, UP, buff=0.2)
        self.play(FadeIn(packet), FadeIn(packet_label), run_time=0.8)
        self.wait_for(b3, used=0.8)

        # --- Beat 4: Into Prompt ---
        b4 = str(beats / "04_prompt.mp3")
        self.add_sound(b4)
        self.play(
            packet.animate.move_to(prompt_node.get_center()),
            packet_label.animate.move_to(prompt_node.get_top() + UP * 0.35),
            run_time=0.9,
        )
        self.play(
            prompt_node[0].animate.set_stroke(WHITE, width=4),
            Transform(
                packet_label,
                Text("ChatPromptValue", font="Monospace", font_size=14, color=BLUE_B).move_to(
                    prompt_node.get_top() + UP * 0.35
                ),
            ),
            run_time=0.5,
        )
        self.play(prompt_node[0].animate.set_stroke(BLUE, width=2), run_time=0.3)
        self.wait_for(b4, used=1.7)

        # --- Beat 5: Into LLM ---
        b5 = str(beats / "05_llm.mp3")
        self.add_sound(b5)
        self.play(
            packet.animate.move_to(llm_node.get_center()),
            packet_label.animate.move_to(llm_node.get_top() + UP * 0.35),
            run_time=0.9,
        )
        self.play(
            llm_node[0].animate.set_stroke(WHITE, width=4),
            Transform(
                packet_label,
                Text("AIMessage", font="Monospace", font_size=14, color=GREEN_B).move_to(
                    llm_node.get_top() + UP * 0.35
                ),
            ),
            run_time=0.5,
        )
        self.play(llm_node[0].animate.set_stroke(GREEN, width=2), run_time=0.3)
        self.wait_for(b5, used=1.7)

        # --- Beat 6: Into Parser & Exit ---
        b6 = str(beats / "06_parser.mp3")
        self.add_sound(b6)
        self.play(
            packet.animate.move_to(parser_node.get_center()),
            packet_label.animate.move_to(parser_node.get_top() + UP * 0.45),
            run_time=0.9,
        )
        self.play(
            parser_node[0].animate.set_stroke(WHITE, width=4),
            Transform(
                packet_label,
                Text(
                    "Structured\nObj",
                    font="Monospace",
                    font_size=14,
                    color=ORANGE,
                    line_spacing=0.9,
                ).move_to(parser_node.get_top() + UP * 0.45),
            ),
            run_time=0.5,
        )
        self.play(parser_node[0].animate.set_stroke(ORANGE, width=2), run_time=0.3)
        self.play(
            packet.animate.next_to(parser_node, RIGHT, buff=0.45),
            packet_label.animate.next_to(parser_node, RIGHT, buff=0.25).shift(UP * 0.45),
            run_time=0.8,
        )
        self.wait_for(b6, used=2.5)

        # --- Beat 7: Compact Terminal Output Box ---
        b7 = str(beats / "07_terminal.mp3")
        self.add_sound(b7)
        term_box = RoundedRectangle(
            corner_radius=0.1,
            width=7.4,
            height=1.25,
            color=GRAY_B,
            fill_color="#111111",
            fill_opacity=0.92,
        ).to_edge(DOWN, buff=0.4)
        term_text = Text(
            '>>> result\nTopicSummary(title="Pipes", key_points=3, valid=True)',
            font="Monospace",
            font_size=16,
            color=GREEN_A,
            line_spacing=1.1,
        ).move_to(term_box.get_center())
        terminal = VGroup(term_box, term_text)

        self.play(
            FadeOut(pipe_analogy),
            FadeOut(code),
            FadeIn(terminal, shift=UP * 0.2),
            run_time=0.9,
        )
        self.wait_for(b7, used=0.9)

        # --- Beat 8: Swap the Provider (ChatGPT -> Claude -> Ollama) ---
        b8 = str(beats / "08_swap_model.mp3")
        self.add_sound(b8)
        sub_gpt = Text("ChatOpenAI (GPT)", font_size=13, color=TEAL_B).move_to(
            llm_node[0].get_center() + DOWN * 0.25
        )
        sub_claude = Text("ChatAnthropic (Claude)", font_size=12, color=PURPLE_B).move_to(
            llm_node[0].get_center() + DOWN * 0.25
        )
        sub_ollama = Text("ChatOllama (local)", font_size=13, color=GREEN_B).move_to(
            llm_node[0].get_center() + DOWN * 0.25
        )

        self.play(
            llm_node[0].animate.set_stroke(TEAL, width=4),
            Transform(llm_node[2], sub_gpt),
            run_time=0.7,
        )
        self.wait(0.8)
        self.play(
            llm_node[0].animate.set_stroke(PURPLE, width=4),
            Transform(llm_node[2], sub_claude),
            run_time=0.7,
        )
        self.wait(0.8)
        self.play(
            llm_node[0].animate.set_stroke(GREEN, width=4),
            Transform(llm_node[2], sub_ollama),
            run_time=0.7,
        )
        self.play(llm_node[0].animate.set_stroke(GREEN, width=2), run_time=0.3)
        self.wait_for(b8, used=4.0)

        # --- Beat 9: ValidationError & Introducing LangGraph ---
        b9 = str(beats / "09_langgraph_hook.mp3")
        self.add_sound(b9)
        error_tag = Text(
            "ValidationError!",
            font="Monospace",
            font_size=15,
            color=RED_B,
        ).next_to(parser_node, UP, buff=0.25)

        retry_arrow = CurvedArrow(
            start_point=parser_node.get_bottom() + DOWN * 0.05,
            end_point=llm_node.get_bottom() + DOWN * 0.05,
            angle=-PI / 2.2,
            color=RED,
            stroke_width=4,
        )
        retry_label = Text(
            "LangGraph: cyclic retry loop",
            font="Monospace",
            font_size=16,
            color=RED_B,
        ).next_to(retry_arrow, DOWN, buff=0.15)
        lg_subtitle = Text(
            "Built for loops, retries & state",
            font_size=14,
            color=GRAY_B,
        ).next_to(retry_label, DOWN, buff=0.12)

        self.play(
            FadeOut(terminal),
            FadeOut(packet),
            FadeOut(packet_label),
            parser_node[0].animate.set_stroke(RED, width=4),
            FadeIn(error_tag, shift=DOWN * 0.1),
            run_time=0.8,
        )
        self.play(
            Create(retry_arrow),
            Write(retry_label),
            FadeIn(lg_subtitle, shift=UP * 0.1),
            run_time=1.2,
        )
        self.wait_for(b9, used=2.0)

        # --- Beat 10: Complete Closing Thought & End Card ---
        b10 = str(beats / "10_outro.mp3")
        self.add_sound(b10)

        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)

        takeaway_title = Text(
            "When to Use Which", font_size=34, weight=BOLD, color=YELLOW_B
        ).to_edge(UP, buff=1.1)
        line1 = Text(
            "LangChain (LCEL)  ->  Clean, linear pipelines",
            font="Monospace",
            font_size=22,
            color=BLUE_B,
        )
        line2 = Text(
            "LangGraph         ->  Loops, retries & state",
            font="Monospace",
            font_size=22,
            color=RED_B,
        )
        summary = VGroup(line1, line2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.45
        ).move_to(UP * 0.2)
        next_up = Text(
            "Next: Building the retry loop in Python",
            font_size=24,
            color=GRAY_B,
        ).next_to(summary, DOWN, buff=0.9)

        self.play(Write(takeaway_title), run_time=0.8)
        self.play(FadeIn(line1, shift=RIGHT * 0.2), run_time=0.7)
        self.play(FadeIn(line2, shift=RIGHT * 0.2), run_time=0.7)
        self.play(FadeIn(next_up, shift=UP * 0.15), run_time=0.8)
        self.wait_for(b10, used=3.8)

        # Gentle hold + fade to black
        self.wait(1.2)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)
        self.wait(0.4)

