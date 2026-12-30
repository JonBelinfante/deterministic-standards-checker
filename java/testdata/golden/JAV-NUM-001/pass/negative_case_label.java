// java-kind: library

package com.example;

public class NegativeCaseLabel {
    String describe(int code) {
        switch (code) {
            case -5:
                return "low";
            default:
                return "other";
        }
    }
}
