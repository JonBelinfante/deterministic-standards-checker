// java-kind: library

package com.example;

public class ThisShadowedField {
    private String text = "";

    void repeat(String part, int times) {
        for (int round = 0; round < times; round++) {
            String text = "";
            this.text += part;
        }
    }
}
