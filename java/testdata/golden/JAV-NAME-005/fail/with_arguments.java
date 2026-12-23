// java-kind: library

package com.example;

public enum WithArguments {
    Red(1),
    GREEN(2);

    private final int code;

    WithArguments(int code) {
        this.code = code;
    }
}
