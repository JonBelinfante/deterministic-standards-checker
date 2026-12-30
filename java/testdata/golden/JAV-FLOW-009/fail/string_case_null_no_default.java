// java-kind: library

package com.example;

public class StringCaseNullNoDefault {
    void run(String mode) {
        switch (mode) {
            case "a" -> step();
            case null -> step();
        }
    }

    void step() {
    }
}
