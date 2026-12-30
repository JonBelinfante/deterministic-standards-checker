// java-kind: library

package com.example;

public class FormattedValue {
    public String run(String name, int count) {
        return ("user " + name).formatted(count);
    }
}
