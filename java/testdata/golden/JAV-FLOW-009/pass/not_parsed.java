// java-kind: library

package com.example;

public class NotParsed {
    void run(String mode) {
        switch (mode) {
            case "fast" -> step();
        }
    }

    int step() {
        return 1
    }
}
