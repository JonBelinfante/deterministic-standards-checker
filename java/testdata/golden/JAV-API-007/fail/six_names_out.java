// java-kind: library

package com.example;

public class SixNamesOut {
    public void run(String text) {
        System.out.print(text);
        System.out.println(text);
        System.out.printf("%s", text);
        System.out.format("%s", text);
        System.out.write(1);
        System.out.append(text);
    }
}
