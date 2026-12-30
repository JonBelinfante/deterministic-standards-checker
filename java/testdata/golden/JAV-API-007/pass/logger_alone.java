// java-kind: library

package com.example;

public interface Logger {
    default void log(String text) {
        System.out.println(text);
    }
}
