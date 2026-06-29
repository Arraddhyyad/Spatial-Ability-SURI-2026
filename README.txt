HOW TO RUN THE STUDY
====================

Every time we want to run a session:

1. Open PowerShell
2. Navigate to the study folder:
   cd C:\Users\adixit37\Desktop\study_tests

3. Run the study:
   & "C:\Users\adixit37\AppData\Local\Programs\PsychoPy\python.exe" run_study.py

4. Type the participant ID when prompted and press Enter

Output files are saved automatically to:
   C:\Users\adixit37\Desktop\study_tests\output\[participant_id]\

To run a single test (e.g. just PSVT for testing):
   & "C:\Users\adixit37\AppData\Local\Programs\PsychoPy\python.exe" PSVT.py

NOTES
-----
- The "Monitor specification not found" warning is harmless, ignore it
- Press Escape at any time to quit a test early
- Press S during the 2-minute break to skip it
- Results save automatically even if you quit early mid-session
