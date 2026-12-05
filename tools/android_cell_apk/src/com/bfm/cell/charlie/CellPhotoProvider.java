package com.bfm.cell.charlie;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.File;
import java.io.FileNotFoundException;

public class CellPhotoProvider extends ContentProvider {
    @Override
    public boolean onCreate() {
        return true;
    }

    @Override
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws FileNotFoundException {
        if (getContext() == null || uri == null || uri.getPath() == null) {
            throw new FileNotFoundException("Invalid URI");
        }
        String cleanName = new File(uri.getPath()).getName();
        File dir = new File(getContext().getCacheDir(), "photos");
        if (!dir.exists()) {
            dir.mkdirs();
        }
        File target = new File(dir, cleanName);
        int pmode = mode != null && mode.contains("w")
            ? (ParcelFileDescriptor.MODE_CREATE | ParcelFileDescriptor.MODE_READ_WRITE)
            : ParcelFileDescriptor.MODE_READ_ONLY;
        return ParcelFileDescriptor.open(target, pmode);
    }

    @Override
    public String getType(Uri uri) {
        return "image/jpeg";
    }

    @Override
    public Cursor query(Uri uri, String[] projection, String selection, String[] selectionArgs, String sortOrder) {
        if (getContext() == null || uri == null || uri.getPath() == null) {
            return null;
        }
        String cleanName = new File(uri.getPath()).getName();
        File target = new File(new File(getContext().getCacheDir(), "photos"), cleanName);
        String[] cols = (projection != null && projection.length > 0)
            ? projection
            : new String[] { OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE };
        MatrixCursor mc = new MatrixCursor(cols, 1);
        Object[] row = new Object[cols.length];
        for (int i = 0; i < cols.length; i++) {
            if (OpenableColumns.DISPLAY_NAME.equals(cols[i])) {
                row[i] = cleanName;
            } else if (OpenableColumns.SIZE.equals(cols[i])) {
                row[i] = target.exists() ? Long.valueOf(target.length()) : Long.valueOf(0L);
            } else {
                row[i] = null;
            }
        }
        mc.addRow(row);
        return mc;
    }

    @Override
    public Uri insert(Uri uri, ContentValues values) {
        return null;
    }

    @Override
    public int delete(Uri uri, String selection, String[] selectionArgs) {
        return 0;
    }

    @Override
    public int update(Uri uri, ContentValues values, String selection, String[] selectionArgs) {
        return 0;
    }
}
