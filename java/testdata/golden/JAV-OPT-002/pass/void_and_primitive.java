// java-kind: library

package com.example;

public class VoidAndPrimitive {
    public void stop(String key) {
        if (key.isEmpty()) {
            return;
        }
    }

    public int count(String key) {
        return key.length();
    }
}
