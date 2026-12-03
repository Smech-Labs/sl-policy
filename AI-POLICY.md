# Smech Labs: AI-Assisted Contributions Policy

Status: adopted by Smech Labs. AI-assisted contributions are permitted under
the disclosure and accountability rules below.

## 1. Principle

Smech Labs does not ban AI tools. It bans **hiding** their use and bans
**unaccountable** work. A contribution is judged by whether a named human
understands it, tested it, and stands behind it, and by whether its origin is
stated truthfully.

This fits the charter's behavior-over-identity approach (Art. 3): we judge what
a contribution does and how honest it is, not who the contributor is.

## 2. Who may use AI tools

Anyone may use AI tools on Smech Labs projects, under Section 3. The policy
names three groups because their need for AI help is strongest, and a ban would
shut them out:

- **The Founder.** The Founder builds and maintains Smech Labs projects with AI
  assistance and says so openly.
- **Beginners.** People who are learning to code, including very young
  contributors. AI may explain, draft and review, and the contributor is
  expected to learn what the change does (see 3.3).
- **Disabled people.** Anyone for whom AI tools make reading, writing, coding or
  communicating possible or much easier. This includes speech and typing aids,
  translation and dictation. No proof of disability is ever asked for
  (Art. 3: no collection of identity or age data).

## 3. Conditions (apply to everyone)

1. **Accountability.** Every contribution has a named human submitter (a
   pseudonym is fine). That person is responsible for it, answers review
   questions, and fixes defects.
2. **Disclosure.** Contributions made with AI help say so in the commit message,
   using the trailer `Assisted-by: <model name>`. Hiding AI use, or
   stripping the trailer to get past a rule, is a violation. The rule applies to
   the project the work is submitted to, so it also covers work sent upstream
   (see Section 5).
3. **Understanding.** The submitter can explain what the change does and why.
   For beginners, the maintainers will help with that, and "the AI wrote it and I
   don't know" is a reason to ask for help, not a reason to reject the person.
4. **Testing.** The change is tested and the commit says how. Hardware changes
   say which device and which result.
5. **Human prose.** Commit messages and MR descriptions state what the human
   knows and checked. Tools may help with translation, grammar and structure.
6. **Licensing.** The submitter checks that nothing is copied from an
   incompatible source. When AI output looks like existing code, check it. Where
   a project requires DCO or CLA sign-off, the submitter's sign-off means they
   accept those terms.
7. **Security.** Security-sensitive changes (crypto, authentication, privilege)
   get a second reviewer who is not the author.

## 4. Review and enforcement

- Maintainers may ask questions about any contribution and may decline one that
  fails Section 3. Declining a contribution is not declining the person.
- The remedy for a missing disclosure or an unaccountable submission is to ask
  for it to be fixed. Repeated, deliberate concealment is handled under the Code
  of Conduct like any other dishonesty.
- No age checks, no identity checks, and no AI-detection software are used.
  Detection tools are unreliable and would conflict with Art. 3, so the policy
  runs on honesty and review.

## 5. Other projects' rules come first

When Smech Labs work is sent to another project, that project's AI policy
decides. If it bans or restricts AI-assisted work, the Association either follows
the rule or keeps the work in its own repositories. It does not disguise
authorship, remove disclosure, or use aliases to avoid a rule.

Check the destination project's current policy before each submission; its rules
may change.

## 6. Reasons, stated plainly

- A ban cannot be enforced and would exclude beginners and disabled people.
- Honesty about origin protects reviewers, who are the scarce resource.
- Accountability keeps quality up without singling out a tool.
- Concerns about energy use, labor conditions and training data are real. The
  Association prefers self-hosted or EU-hosted models where practical, and does
  does not require anyone to agree on those questions to contribute.
