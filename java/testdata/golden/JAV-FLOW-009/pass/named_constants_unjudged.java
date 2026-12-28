// java-kind: library

package com.example;

public class NamedConstantsUnjudged {
    static final int FAST = 1;
    static final int SLOW = 2;

    void run(int mode) {
        switch (mode) {
            case FAST -> step();
            case SLOW -> step();
        }
    }

    void step() {
    }
}
