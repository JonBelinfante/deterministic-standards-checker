// java-kind: library

package com.example;

public class TwoFindings {
    public String first(String name) {
        return String.format("user " + name);
    }

    public String second(String name) {
        return String.format("admin " + name);
    }
}
