\version "2.24.0"

\header {
  title = "Victory Theme"
  tagline = ##f
}

melody = \relative c'' {
  \key c \major
  \tempo 4 = 120
  \repeat volta 2 {
    c4 e g c |
    b4 g e g |
    a4 c e c |
    g2 r2 |
    c4 e g c |
    d4 b g b |
    a4 f a c |
    g2 e2 |
    f4 a c a |
    g4 b d b |
    c4 e g e |
    d2 b2 |
    c4 e g c |
    e4 d c b |
    a4 g f e |
    c2. r4 |
  }
}

harmony = \relative c' {
  \clef treble
  \key c \major
  \repeat volta 2 {
    c4 e g e |
    d4 g b g |
    c4 e a e |
    d4 g b g |
    c4 e g e |
    d4 g b g |
    c4 f a f |
    e4 g c g |
    f4 a c a |
    g4 b d b |
    c4 e g e |
    g4 b d b |
    c4 e g e |
    c4 g e g |
    f4 a c a |
    g2 c2 |
  }
}

drumpart = \drummode {
  \repeat volta 2 {
    bd8 hh sn hh bd8 hh sn hh |
    bd8 hh sn hh bd8 sn sn hh |
    bd8 hh sn hh bd8 hh sn hh |
    bd8 hh sn hh bd4 sn4 |
    bd8 hh sn hh bd8 hh sn hh |
    bd8 hh sn hh bd8 sn sn hh |
    bd8 hh sn hh bd8 hh sn hh |
    bd8 hh sn hh bd4 sn4 |
    bd8 hh sn hh bd8 hh sn hh |
    bd8 hh sn hh bd8 sn sn hh |
    bd8 hh sn hh bd8 hh sn hh |
    bd8 hh sn hh bd4 sn4 |
    bd8 hh sn hh bd8 hh sn hh |
    bd8 hh sn hh bd8 sn sn hh |
    bd8 hh sn hh bd8 hh sn hh |
    bd8 sn bd sn hh4 hh4 |
  }
}

\score {
  <<
    \new Staff \with { midiInstrument = #"brass section" } { \melody }
    \new Staff \with { midiInstrument = #"string ensemble 1" } { \harmony }
    \new DrumStaff { \drumpart }
  >>
  \midi { }
  \layout { }
}
