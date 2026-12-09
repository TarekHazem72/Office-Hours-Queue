Feature: Session management
  As an instructor
  I want to open and close office-hours sessions
  So that students can only join while I am available

  Scenario: Instructor successfully opens a session
    Given the instructor is logged in
    And no session is currently active
    When the instructor opens an office-hours session
    Then the session status becomes Open
    And students can join the queue

  Scenario: Instructor attempts to open a duplicate session
    Given the instructor already has an open session
    When the instructor attempts to open another session
    Then the system prevents the duplicate session

  Scenario: Instructor closes an active session
    Given an office-hours session is open
    When the instructor closes the session
    Then the session status becomes Closed
    And students cannot join the queue

  Scenario: Instructor attempts to close an inactive session
    Given there is no active session
    When the instructor attempts to close a session
    Then the system displays an appropriate error
