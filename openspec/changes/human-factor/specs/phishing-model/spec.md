## ADDED Requirements

### Requirement: Phishing click probability calculation
Система SHALL рассчитывать вероятность клика на фишинговое письмо по формуле: P_click = email_score*0.35 + personality_score*0.25 + state_score*0.25 + context_score*0.15

#### Scenario: Email score calculation
- **WHEN** рассчитывается email_score
- **THEN** используется формула: sophistication*0.4 + sender_credibility*0.3 + urgency*0.2 + relevance*0.1

#### Scenario: Personality score calculation
- **WHEN** рассчитывается personality_score
- **THEN** используется формула: curiosity*0.3 + (1-awareness)*0.3 + authority*urgency*0.2 + openness*0.2

#### Scenario: State score calculation
- **WHEN** рассчитывается state_score
- **THEN** используется формула: (1-alertness)*0.4 + fatigue*0.3 + stress*0.3

#### Scenario: Context score calculation
- **WHEN** рассчитывается context_score
- **THEN** используется формула: deadline_pressure*0.2 + (hour>16)*0.1

### Requirement: Phishing outcome simulation
Система SHALL симулировать исход фишинговой атаки с использованием BetaDistribution для Монте-Карло симуляций.

#### Scenario: Click probability clamping
- **WHEN** рассчитанная вероятность выходит за пределы [0.05, 0.95]
- **THEN** значение ограничивается диапазоном [0.05, 0.95]

#### Scenario: Monte Carlo simulation
- **WHEN** вызывается simulate_phishing_response с n_trials > 0
- **THEN** выполняется n_trials симуляций с использованием BetaDistribution

#### Scenario: High vs low awareness
- **WHEN** симулируется фишинг для пользователей с high_awareness vs low_awareness
- **THEN** phishing_success_high_awareness < phishing_success_low_awareness

### Requirement: PhishingModel API
Система SHALL предоставлять PhishingModel с методом simulate_phishing_response(email, context).

#### Scenario: Phishing email structure
- **WHEN** создается объект фишингового письма
- **THEN** он содержит: sophistication, sender_credibility, urgency, relevance

#### Scenario: Phishing outcome result
- **WHEN** завершается симуляция фишинга
- **THEN** возвращается PhishingOutcome с: clicked (bool), click_probability (float), trials (int)
