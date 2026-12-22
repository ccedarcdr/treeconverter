# treeconverter
A Python conversion tool for converting .wav and .frq file names for UTAU recordings from Romaji to Hiragana and vice versa.

# NOTICE
⚠️ <ins>**This tool was AI-assisted using Google Gemini.**</ins> It wrote the base code (core assets), as well as did corrections when the code was flawed or non-working. I did roughly 40% of the work.
   If you are not okay with this, I completely understand. You are free to use the code however to study and rebuild your own version using any means, and it is highly encouraged.
   You have my permission to redistribute your rebuild/heavy edits and credit to me (cdr) is not necessary for it. (But if you would like to credit me for the idea, I'd be very happy.)

# WHAT IS "TREECONVERTER"?
"treeconverter" is a Python script that converts all text in your folder, as well as any folder inside (with a 1 folder depth limit, as to not accidentally convert undesired files)
from Hiragana/Katakana/Kanji to Romaji, and from Romaji to Hiragana/Katakana/Kanji. As of right now, these files work with Windows 11. I have not tested them on any other OS at this time.

# WHAT IS HIRAGANA, KATAKANA, KANJI, AND ROMAJI?
<ins>These are the core writing styles of the Japanese (日本語) language. If you are already aware of what these are, you may ignore the following and continue to the "HOW TO USE TREECONVERTER" section of this readme.</ins>
<br>
<br>
**Hiragana** -- Hiragana (平仮名) is the main Japanese syllabary used to write native Japanese words. Hiragana are typically made up of one to two Romaji characters (ex. [ka] = か)
                It is typically taught to children as it is much more simple to write than Kanji. Most UTAU samples are aliased to read Hiragana so that they may function universally
                with any Japanese UST. (If the voicebank is Japanaese, of course.)
<br>
<br>
**Katakana** -- Katakana (カタカナ) is the main Japanese syllabary used to write loanwords from other languages (typically English). It can be used to describe non-native words or names,
               such as "グレープ" for the word "grape" on food packaging, or English names such as "セアラー" for "Sarah". Katakana is typically never used in UTAU, however it can still
               be read by the program itself in the event that the user records and aliases Katakana. It is not required for UTAU use, but can be handy to know.
<br>
<br>
**Kanji** -- Kanji (漢字) is perhaps the most difficult part of Japanese to learn, as these are borrowed characters and words from early forms of the Chinese language.
             Kanji is used by most Japanese adults in everyday life. While Kanji is not often encountered in UTAU, it can be encountered if you are using native Japanese-speaking
             voicebanks that use these for omake (extras) aliases.
             (While many people in the West use "a R" for an end rest or breath for あ, this is not common in Japanese voicebanks.
             You will more often than not see users using characters such as "息" or "吸" to identify breath sounds. This is one of the many examples for Kanji use within UTAU.)
<br>
<br>
# HOW TO USE TREECONVERTER
1.) Place the corresponding Python (.py) file within the folder that you wish to convert the names of .wav and .frqs of. (In this example, we will be converting Romaji to Hiragana. I will place treeconverter_R2H.py in the main folder of my UTAU voicebank. It can also contain as many pitches as you'd like, as long as you do not have pitch folders within pitch folders.)
<br>
<br>
2.) Click on your Python (.py) file once it is placed within the folder. It will show you a progress bar with the number of files remaining as it converts.
<br>
<br>
3.) Once finished and the window closes, you shouldn't have to do anything else. **Please keep in mind this converts _all_ Hiragana and Romaji sound files, meaning if you have something named in Romaji or vice versa within your file(s), it will be converted along with the other .wav or .frq files.** (Example: "sample.wav" may accidentally convert to "さmpレ.wav" if you do not remove it from the location before Romaji to Hiragana conversion.)
<br>
<br>
4.) **(Optional)** -- If you would like to convert your files back to their original state, you can always use the opposite Python (.py) file to convert all .wavs and .frqs back to their previous versions.
<br>
<br>
# KEY NOTES/KNOWN FLAWS (as of version 1.00)
1.) I would like to eventually eliminate all forms of AI use from the code. If you would like to contribute to or edit the code, please feel free to and I will upload any edits that are passable as an official update with proper credits to you.
<br>
<br>
2.) **As stated before, this converts _all_ Hiragana and Romaji sound files, meaning if you have a .wav or .frq named in Romaji or Hiragana within your file(s), it will be converted along with the other .wav or .frq files as well. Please keep all "sample.wav" files and any extras out of the directory and child folders until after conversion.** _(Alternatively, you could also hide them two folders deep within a vocal library and they will not convert. This should be kept in mind for omake (extra) samples, such as pre-recorded voice lines for voice acting, etc.)_
<br>
<br>
3.) The Python (.py) file is completely free to edit to your liking. I may not have implemented every extra sound or Kanji that is used for conversion, so if you would like to edit it to include alternate conversions, feel free to! All you would have to do is place each **individual** conversion in the **CUSTOM_CONVERSIONS:** brackets using another sound as a base. (_Example:_ You could edit ```"あ吐": "a_R",``` to instead be ```"あ吐": "aR",``` for end breaths, rather than having an unnecessary underscore.)
<br>
<br>
4.) I am unsure if this works on Linux or MacOS, as well as older Windows OS formats (Vista, XP, etc.) If you would like to test these out, please let me know how they function!
<br>
<br>
5.) I would like to add more conversion methods in the future for alternate forms of .frqs (such as .pmk and .llsm files). Please keep an eye out on the **Releases** page for updated files!
<br>
<br>
_cdr, 2026_
