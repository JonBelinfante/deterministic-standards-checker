// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;
import java.util.zip.GZIPInputStream;

public class ZipStreamClosed {
    public void run(InputStream source) throws IOException {
        GZIPInputStream in = new GZIPInputStream(source);
        try {
            in.read();
        } finally {
            in.close();
        }
    }
}
