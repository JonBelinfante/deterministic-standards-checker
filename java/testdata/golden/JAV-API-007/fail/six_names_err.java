// java-kind: library

package com.example;

public class SixNamesErr {
    public void run(String text) {
        System.err.print(text);
        System.err.println(text);
        System.err.printf("%s", text);
        System.err.format("%s", text);
        System.err.write(1);
        System.err.append(text);
    }
}
