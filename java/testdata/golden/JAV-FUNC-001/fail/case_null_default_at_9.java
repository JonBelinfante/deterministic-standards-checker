// java-kind: library

package com.example;

public class CaseNullDefaultAt9 {
    void run(String text) {
        switch (text) {
            case "a" -> step();
            case null, default -> step();
        }
        if (text.length() == 1) {
            step();
        }
        if (text.length() == 2) {
            step();
        }
        if (text.length() == 3) {
            step();
        }
        if (text.length() == 4) {
            step();
        }
        if (text.length() == 5) {
            step();
        }
    }

    void step() {
    }
}
