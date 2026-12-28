// java-kind: library

package com.example;

public class SharedConstantsOneEnumNamed {
    enum Mode {
        FAST, SLOW
    }

    enum Speed {
        FAST, SLOW, IDLE
    }

    void run(Mode mode) {
        switch (mode) {
            case FAST -> step();
            case SLOW -> step();
        }
    }

    void step() {
    }
}
