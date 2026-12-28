// java-kind: library

package com.example;

import java.io.IOException;
import java.io.PrintStream;

public class Lookalikes {
    public void run(Holder holder) throws IOException {
        int next = System.in.read();
        System.console().printf("%d", next);
        holder.out.println(next);
        System.getProperty("user.name");
        System.lineSeparator();
    }

    private static final class Holder {
        private PrintStream out;
    }
}
