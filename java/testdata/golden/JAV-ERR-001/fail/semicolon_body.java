// java-kind: library

package com.example;

public class SemicolonBody {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException e) {
            ;
        }
    }
}
