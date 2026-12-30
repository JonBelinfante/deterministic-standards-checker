// java-kind: library

package com.example;

enum Mode {
    ON, OFF, AUTO
}

public class TopLevelEnum {
    void run(Mode mode) {
        switch (mode) {
            case ON -> step();
            case OFF -> step();
        }
    }

    void step() {
    }
}
