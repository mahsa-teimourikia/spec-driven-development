import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { runInNewContext } from 'node:vm';

const html = readFileSync(new URL('../quiz/index.html', import.meta.url), 'utf8');
const bank = readFileSync(new URL('../quiz/questions.js', import.meta.url), 'utf8');
const inlineScript = html.match(/<script>([\s\S]*?)<\/script>/)[1];

// Run the page's actual click handler with native FormData lookups.
function loadQuiz() {
  const answers = new FormData();
  const form = {};
  const result = { hidden: true, scrollIntoView() {} };
  const explanations = new Map();
  let click;
  const document = {
    querySelector(selector) {
      if (selector === '#quiz') return form;
      if (selector === '#result') return result;
      if (selector === '#submit') return { addEventListener(event, listener) {
        assert.equal(event, 'click');
        click = listener;
      } };
      assert.match(selector, /^#e\d+$/);
      if (!explanations.has(selector)) explanations.set(selector, { hidden: true });
      return explanations.get(selector);
    },
  };
  const context = { document, FormData: function (element) {
    assert.equal(element, form);
    return answers;
  } };
  const questions = runInNewContext(bank + '\nQUESTIONS;', context);
  runInNewContext(inlineScript, context);
  return {
    questions,
    select(index, option) { answers.set(`q${index}`, String(option)); },
    check(score, feedback) {
      click();
      assert.equal(result.hidden, false);
      assert.ok(result.innerHTML.startsWith(`<strong>${score} / ${questions.length}</strong>`), result.innerHTML);
      for (const [index, label] of feedback.entries()) {
        const explanation = explanations.get(`#e${index}`);
        assert.equal(explanation.hidden, false);
        assert.ok(explanation.textContent.startsWith(label), explanation.textContent);
      }
    },
  };
}

test('an entirely blank quiz earns zero, with the full denominator', () => {
  const quiz = loadQuiz();
  assert.ok(quiz.questions.length > 0);
  quiz.check(0, quiz.questions.map(() => 'Unanswered. '));
});

test('selecting a correct first option earns one point', () => {
  const quiz = loadQuiz();
  const index = quiz.questions.findIndex(({ answer }) => answer === 0);
  assert.notEqual(index, -1);
  quiz.select(index, 0);
  quiz.check(1, quiz.questions.map((_, i) => i === index ? 'Correct. ' : 'Unanswered. '));
});

test('selecting one wrong answer earns zero', () => {
  const quiz = loadQuiz();
  const { answer, options } = quiz.questions[0];
  quiz.select(0, options.findIndex((_, i) => i !== answer));
  quiz.check(0, ['Not yet. ', 'Unanswered. ']);
});

test('a mixed submission counts only the correct answer', () => {
  const quiz = loadQuiz();
  quiz.select(0, quiz.questions[0].answer);
  const { answer, options } = quiz.questions[1];
  quiz.select(1, options.findIndex((_, i) => i !== answer));
  quiz.check(1, ['Correct. ', 'Not yet. ', 'Unanswered. ']);
});
