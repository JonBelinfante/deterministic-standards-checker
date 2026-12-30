// java-kind: library

package com.example;

public class TwoResources {
    void run() {
        try (var first = open(); var second = open()) {
            go();
        }
    }
}
