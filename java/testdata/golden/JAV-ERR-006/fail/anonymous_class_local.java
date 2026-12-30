// java-kind: library

package com.example;

import java.util.Scanner;

public class AnonymousClassLocal {
    public Runnable build(String text) {
        Scanner first = new Scanner(text);
        first.close();
        return new Runnable() {
            @Override
            public void run() {
                Scanner scanner = new Scanner(text);
                try {
                    scanner.nextLine();
                } finally {
                    scanner.close();
                }
            }
        };
    }
}
