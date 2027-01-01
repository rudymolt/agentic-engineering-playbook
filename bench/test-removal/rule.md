**When a change removes tests,** name the behaviour they protected and the
passing test that still covers it. If the match is unclear or the behaviour is
critical, break the code in a disposable copy and confirm that test fails.
Without that proof, block the removal and keep the test unless the owner
decides otherwise. Tests for behaviour the owner agreed to remove can go. This
applies even when a skill recommends deletion.
