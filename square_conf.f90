!*****************************************************************************
!          Initial configuration for mcnvt (2D): N atoms on a rectangular
!          lattice inside a square box at rho* = 0.64.
!          Writes mc-conf.data (x y in Angstrom, then the box length).
!*****************************************************************************
program square_conf
    implicit double precision(a-h,o-z)

    ! Reading data (only natoms and sigma are used here)
    open(1, file='mc-lj.data', status='old')
    read(1,*) ncycl, nsamp
    read(1,*) natoms
    read(1,*) tref
    read(1,*) sigma, epsil
    read(1,*) deltax
    close(1)

    rho=0.64d0 !reduced density rho* (dimensionless)
    boxlength = sigma*sqrt(natoms/rho) !boxlength in Angstrom

    nx = ceiling(sqrt(dble(natoms)))
    ny = ceiling(dble(natoms)/dble(nx))

    open(2, file='mc-conf.data', status='replace')
    n = 0
    do j = 0, ny-1
        do i = 0, nx-1
            if (n < natoms) then
                write(2,*) (dble(i)/nx)*boxlength, (dble(j)/ny)*boxlength
                n = n + 1
            end if
        end do
    end do
    write(2,*) boxlength

    close(2)

    end program square_conf
