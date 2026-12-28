// java-kind: library

package com.example;

import java.util.concurrent.TimeUnit;

public class EnumNotInFile {
    void run(TimeUnit unit) {
        switch (unit) {
            case SECONDS -> step();
            case MINUTES -> step();
        }
    }

    void step() {
    }
}
