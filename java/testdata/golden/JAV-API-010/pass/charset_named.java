// java-kind: library

package com.example;

import java.io.File;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;
import java.nio.charset.Charset;
import java.nio.charset.StandardCharsets;

public class CharsetNamed {
    public Object[] run(File file, String text, byte[] bytes, Charset charset)
            throws IOException {
        return new Object[] {
            "abc".getBytes(StandardCharsets.UTF_8),
            text.getBytes(charset),
            new FileReader(file, StandardCharsets.UTF_8),
            new FileWriter(file, StandardCharsets.UTF_8),
            new FileWriter(file, StandardCharsets.UTF_8, true),
            new String(bytes, StandardCharsets.UTF_8),
        };
    }
}
