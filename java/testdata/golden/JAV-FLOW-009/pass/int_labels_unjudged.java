// java-kind: library

package com.example;

public class IntLabelsUnjudged {
    void run(int number, char letter) {
        switch (number) {
            case 1 -> step();
            case 2 -> step();
        }
        switch (letter) {
            case 'a' -> step();
            case 'b' -> step();
        }
    }

    void step() {
    }
}
