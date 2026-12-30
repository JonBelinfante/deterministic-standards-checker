// java-kind: library

package com.example;

public class DefaultLabelIsNotAModifier {
    void run() {
        switch (kind) {
            case 1:
                go();
                break;
            default:
                stop();
        }
    }
}
