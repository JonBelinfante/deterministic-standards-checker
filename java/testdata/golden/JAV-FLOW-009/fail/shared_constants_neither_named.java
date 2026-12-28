// java-kind: library

package com.example;

public class SharedConstantsNeitherNamed {
    enum Mode {
        FAST, SLOW, IDLE
    }

    enum Speed {
        FAST, SLOW, STOP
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
