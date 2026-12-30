// java-kind: library

package com.example;

public class SwitchCaseDeclaration {
    private String text = "";

    void repeat(String part, int times) {
        for (int round = 0; round < times; round++) {
            switch (round) {
                case 1:
                    String text = "";
                    text += part;
                    break;
                default:
                    break;
            }
        }
    }
}
