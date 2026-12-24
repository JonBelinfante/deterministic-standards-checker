// java-kind: application

package com.example;

public class ApplicationKind {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException e) {
        }
    }
}
