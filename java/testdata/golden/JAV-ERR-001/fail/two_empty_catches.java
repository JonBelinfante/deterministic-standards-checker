// java-kind: library

package com.example;

public class TwoEmptyCatches {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException e) {
        } catch (RuntimeException e) {
            // ignored
        }
    }
}
