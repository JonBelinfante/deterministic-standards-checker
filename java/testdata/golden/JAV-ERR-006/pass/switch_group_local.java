// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;
import java.io.Reader;

public class SwitchGroupLocal {
    private Reader r;

    public void run(int code, String name) throws IOException {
        switch (code) {
            case 1:
                FileReader r = new FileReader(name);
                r.read();
                break;
            default:
                break;
        }
        try {
            work();
        } finally {
            r.close();
        }
    }

    private void work() {
    }
}
