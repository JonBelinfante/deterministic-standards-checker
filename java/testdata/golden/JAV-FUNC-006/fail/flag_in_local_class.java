// java-kind: library

package com.example;

public class FlagInLocalClass {
    void render(boolean compact) {
        class Helper {
            void help() {
                while (compact) {
                    step();
                }
            }
        }
        new Helper().help();
    }

    void step() {
    }
}
