Feature: Queue registration
  As a student
  I want to join and leave a queue
  So that I get help in turn

  Scenario: Student successfully joins
    Given an office-hours session is open
    And the student is not already in the queue
    When the student submits a topic and joins
    Then the student is added to the queue
    And the student receives a queue position

  Scenario: Student attempts to join a closed queue
    Given an office-hours session is closed
    When the student attempts to join
    Then the system rejects the request

  Scenario: Student attempts to join twice
    Given the student already has a place in an open queue
    When the student attempts to join again
    Then the system rejects the second entry
    And the original queue position is preserved

  Scenario: Student joins after completing a previous request
    Given the student has completed their previous request
    And the office-hours session is still open
    When the student attempts to join again
    Then the system evaluates the request as a new entry
