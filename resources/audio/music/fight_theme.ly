\version "2.24.0"

\header {
  title = "Fight Theme"
  tagline = ##f
}

melody = \relative c'' {
  \key e \minor
  \tempo 4 = 168
  \repeat volta 2 {
    e8 g b e d b g e |
    fis8 a cis fis e cis a fis |
    e8 g b e d b g b |
    cis8 e gis b a gis e cis |
    e8 g b e d b g e |
    fis8 a cis fis e cis a fis |
    b8 a g fis e d cis b |
    e4 g b2 |
  }
}

bass = \relative c, {
  \clef bass
  \key e \minor
  \repeat volta 2 {
    e8 e r e g e r b |
    fis8 fis r fis a fis r cis' |
    e8 e r e g e r b |
    cis8 cis r cis gis cis, r gis' |
    e8 e r e g e r b |
    fis8 fis r fis a fis r cis' |
    b8 a g fis e d cis b |
    e4 g b2 |
  }
}

drumpart = \drummode {
  \repeat volta 2 {
    bd8 hh sn hh bd bd sn hh |
    bd8 hh sn hh bd bd sn hh |
    bd8 hh sn hh bd bd sn hh |
    bd8 hh sn hh bd sn sn8 hh8 |
    bd8 hh sn hh bd bd sn hh |
    bd8 hh sn hh bd bd sn hh |
    bd8 hh sn hh bd sn bd sn |
    bd8 sn bd sn sn16 sn sn16 sn sn4 |
  }
}

\score {
  <<
    \new Staff \with { midiInstrument = #"lead 1 (square)" } { \melody }
    \new Staff \with { midiInstrument = #"synth bass 1" } { \bass }
    \new DrumStaff { \drumpart }
  >>
  \midi { }
  \layout { }
}
