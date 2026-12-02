import numpy as np
from pathlib import Path
import struct
import os

class bDataLoader:
    """
    IMPORTANT: This program assumes the following directory structure:
                * There is a directory 'data'
                * In 'data' is a directory [filename]
                * In [filename] are the binaries and parameters.txt

    Additionally, the vectorfield binary files are in ascending order.
    """

    def __init__(self, fname: str, data_dir: str | Path = "data") -> None:
        self.fname = fname
        self.parameter_dict = dict(filename=fname)
        self.data_dir = Path(data_dir)
        self.run_dir = self.data_dir / self.fname

        if not self.run_dir.is_dir():
            raise FileNotFoundError(f"Run directory not found: {self.run_dir}")
        
        self.parameter_dict: dict[str, str] = {"filename": fname}
        self.init_param_dict()

        self.Lx = int(self.parameter_dict["Lx"])
        self.Ly = int(self.parameter_dict["Ly"])
        self.N = self.Lx * self.Ly

        self.timestart = float(self.parameter_dict["TSTART"])
        self.timestep = float(self.parameter_dict["TSTEPS"])

        # list of all files
        self.data_list = os.listdir('data/' + self.fname)

        # Remove parameter textfile from this list
        self.data_list.remove('parameters.txt')
        self.number_of_dsets = len(self.data_list)

        self.timelist: list[float] = []
        self.init_timelist()


    def init_param_dict(self) -> None:
        """
        Initialize the parameter dictionary with the parameters from
        the parameter text file.
        """
        with open('data/' + self.fname + '/parameters.txt') as file:
            for line in file:
                entry, value = line.rstrip('\n').split(':')
                self.parameter_dict[entry] = value

    def init_timelist(self) -> None:
        """
        Initialize the timelist from tstart in stepsize tsteps. The advantage
        here is that the program automatically knows the last time step
        """
        for i in range(self.number_of_dsets):
            self.timelist.append(self.timestart + i * self.timestep)

    
    def get_vectorfield(self, bname: str) -> np.ndarray:
        """
        Get the vectorfield from the name of the binary file.
        Note: If J < 0 (antiferromagnetic coupling), subsamples every second
        site along x and y (::2, ::2) for presentation purposes.
        """

        with open('data/' + self.fname + '/' + bname, 'rb') as file:
            binary = file.read()
            data = struct.unpack('f'*int(len(binary)/4), binary)

        ndata = np.asarray(data)

        ndata = ndata.reshape((3, -1))
        field = np.empty((self.Lx, self.Ly, 3))
        field[:,:,0] = ndata[0].reshape((self.Lx, self.Ly)).T
        field[:,:,1] = ndata[1].reshape((self.Lx, self.Ly)).T
        field[:,:,2] = ndata[2].reshape((self.Lx, self.Ly)).T

        if float(self.parameter_dict['J']) < 0:
            # if AFM, use only one sublattice
            return field[::2,::2,:]

        return field
