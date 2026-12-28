// java-kind: library

package com.example;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;

public class OtherReaders {
    public Object[] run(InputStream in, Reader reader, File file) throws IOException {
        return new Object[] {
            new InputStreamReader(in),
            new BufferedReader(reader),
            new FileInputStream(file),
            new FileOutputStream(file),
        };
    }
}
